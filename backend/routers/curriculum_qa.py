"""Custom API routes for the HKU curriculum Q&A tool."""

import json
import logging
from typing import Any, Dict, List, Literal, Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from core.database import get_db
from dependencies.optional_auth import get_optional_user
from models.curriculum_chunks import Curriculum_chunks
from models.curriculum_sources import Curriculum_sources
from models.cached_answers import Cached_answers
from models.qa_history import Qa_history
from models.test_cases import Test_cases
from schemas.auth import UserResponse
from services.curriculum_qa import answer_question, judge_case
from services.corpus_curator import is_bundled, curator_details

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/curriculum", tags=["curriculum"])


class AskRequest(BaseModel):
    question: str = Field(min_length=2)
    curriculum_year: Optional[str] = None
    prefer_cached: bool = True


class Citation(BaseModel):
    source_title: str = ""
    source_url: str = ""
    curriculum_year: str = ""
    section: str = ""
    programme: str = ""
    quote: str = ""
    is_demo: bool = False


class GenerationInfo(BaseModel):
    status: Literal["not_requested", "cached", "live", "fallback", "unavailable"] = "not_requested"
    message: str = ""
    error_code: Optional[str] = None
    model: Optional[str] = None


class AskResponse(BaseModel):
    answer: str
    citations: List[Citation] = []
    intent: str
    category: str
    source_mode: str
    curriculum_year: str = ""
    retrieval_score: float = 0.0
    coverage: Dict[str, Any] = {}
    steps: List[str] = []
    model: Optional[str] = None
    history_id: Optional[int] = None
    steps_taken: List[str] = []
    generation: GenerationInfo = Field(default_factory=GenerationInfo)


class CoverageResponse(BaseModel):
    years: List[str] = []
    sources: List[Dict[str, Any]] = []
    chunk_count: int = 0
    cached_count: int = 0


class RunTestsRequest(BaseModel):
    prefer_cached: bool = True
    case_numbers: Optional[List[int]] = None


class TestResult(BaseModel):
    case_no: int
    question: str
    case_type: str
    expected: str
    pass_criteria: str
    actual_answer: str
    intent: str
    source_mode: str
    curriculum_year: str
    retrieval_score: float
    verdict: str
    verdict_note: str


class RunTestsResponse(BaseModel):
    results: List[TestResult] = []
    passed: int = 0
    failed: int = 0
    warned: int = 0
    total: int = 0


@router.get("/coverage", response_model=CoverageResponse)
async def get_coverage(db: AsyncSession = Depends(get_db)) -> CoverageResponse:
    """Report which curriculum years, sources and baseline answers are loaded."""
    years = sorted({row for row in (await db.scalars(select(Curriculum_chunks.curriculum_year).distinct())).all() if row})
    sources = list((await db.scalars(select(Curriculum_sources).order_by(Curriculum_sources.id))).all())
    chunk_count = len((await db.scalars(select(Curriculum_chunks.id))).all())
    cached_count = len((await db.scalars(select(Cached_answers.id))).all())
    per_source = dict((await db.execute(select(Curriculum_chunks.source_id,func.count()).group_by(Curriculum_chunks.source_id))).all())
    payload = [
        {
            "id": source.id,
            "title": source.title,
            "faculty": source.faculty,
            "programme": source.programme,
            "programme_type": source.programme_type,
            "curriculum_year": source.curriculum_year,
            "source_url": source.source_url,
            "source_type": source.source_type,
            "is_demo": bool(source.is_demo),
            "notes": source.notes,
            "passage_count": per_source.get(source.id,0),
            "editable": not is_bundled(source),
            "display_notes": curator_details(source).get('user_note','') if not is_bundled(source)
                             else (source.notes or '').split('Curated factual notes',1)[-1],
        }
        for source in sources
    ]
    return CoverageResponse(years=years, sources=payload, chunk_count=chunk_count, cached_count=cached_count)


@router.post("/ask", response_model=AskResponse)
async def ask(
    data: AskRequest,
    db: AsyncSession = Depends(get_db),
    current_user: Optional[UserResponse] = Depends(get_optional_user),
) -> AskResponse:
    """Answer a curriculum question with grounded citations, or refuse safely."""
    try:
        result = await answer_question(
            db,
            question=data.question.strip(),
            curriculum_year=data.curriculum_year,
            prefer_cached=data.prefer_cached,
        )
    except Exception as error:  # noqa: BLE001
        logger.error("Ask pipeline failed: %s", error, exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to answer the question. Please retry.") from error

    result["steps_taken"] = result.get("steps") or []
    result["history_id"] = await _save_history(db, current_user, data, result)
    return AskResponse(**result)


async def _save_history(
    db: AsyncSession,
    user: Optional[UserResponse],
    data: AskRequest,
    result: Dict[str, Any],
) -> Optional[int]:
    """Persist the exchange for signed-in students; anonymous users are not stored."""
    if user is None or not getattr(user, "id", None):
        return None
    status = "answered" if result.get("intent") == "normal" else "refused"
    record = Qa_history(
        user_id=str(user.id),
        question=data.question.strip(),
        answer=str(result.get("answer") or ""),
        intent=result.get("intent"),
        citations=json.dumps(result.get("citations") or []),
        curriculum_year=result.get("curriculum_year"),
        source_mode=result.get("source_mode"),
        retrieval_score=str(result.get("retrieval_score")),
        status=status,
    )
    try:
        db.add(record)
        await db.commit()
        return record.id
    except Exception as error:  # noqa: BLE001 - history must never break answering
        logger.warning("Failed to persist Q&A history: %s", error)
        await db.rollback()
        return None


@router.post("/run-tests", response_model=RunTestsResponse)
async def run_tests(
    data: RunTestsRequest,
    db: AsyncSession = Depends(get_db),
) -> RunTestsResponse:
    """Run the proposal evaluation table against the current corpus."""
    statement = select(Test_cases).order_by(Test_cases.case_no)
    cases = list((await db.scalars(statement)).all())
    if data.case_numbers:
        wanted = set(data.case_numbers)
        cases = [case for case in cases if case.case_no in wanted]

    results: List[TestResult] = []
    passed = failed = warned = 0
    for case in cases:
        try:
            outcome = await answer_question(
                db,
                question=case.question,
                curriculum_year=None,
                prefer_cached=data.prefer_cached,
            )
        except Exception as error:  # noqa: BLE001
            logger.error("Test case %s failed: %s", case.case_no, error)
            outcome = {
                "answer": "Pipeline error while running this case.",
                "intent": "error",
                "source_mode": "rule",
                "curriculum_year": "",
                "retrieval_score": 0.0,
                "coverage": {},
            }
        verdict, note = judge_case(
            outcome.get("intent", "error"),
            outcome.get("source_mode", "rule"),
            outcome.get("coverage") or {},
            case.case_type,
        )
        if verdict == "pass":
            passed += 1
        elif verdict == "fail":
            failed += 1
        else:
            warned += 1
        results.append(
            TestResult(
                case_no=case.case_no,
                question=case.question,
                case_type=case.case_type or "",
                expected=case.expected or "",
                pass_criteria=case.pass_criteria or "",
                actual_answer=str(outcome.get("answer") or ""),
                intent=outcome.get("intent", "error"),
                source_mode=outcome.get("source_mode", "rule"),
                curriculum_year=outcome.get("curriculum_year") or "",
                retrieval_score=float(outcome.get("retrieval_score") or 0.0),
                verdict=verdict,
                verdict_note=note,
            )
        )
    return RunTestsResponse(
        results=results,
        passed=passed,
        failed=failed,
        warned=warned,
        total=len(results),
    )
