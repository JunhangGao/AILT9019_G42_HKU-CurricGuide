"""Regression tests use the bundled fixtures, never a live model or user database."""
import json
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest
import pytest_asyncio
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'backend'))
from core.database import Base
from models.cached_answers import Cached_answers
from models.curriculum_chunks import Curriculum_chunks
from models.curriculum_sources import Curriculum_sources
from services import curriculum_qa as qa


@pytest_asyncio.fixture
async def db():
    engine = create_async_engine('sqlite+aiosqlite:///:memory:')
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)
    async with async_sessionmaker(engine, expire_on_commit=False)() as session:
        for name, model in [('curriculum_sources', Curriculum_sources),
                            ('curriculum_chunks', Curriculum_chunks),
                            ('cached_answers', Cached_answers)]:
            rows = json.loads((ROOT / 'backend/mock_data' / f'{name}.json').read_text())
            session.add_all(model(**row) for row in rows)
        await session.commit()
        yield session
    await engine.dispose()


@pytest.mark.parametrize('year', ['2024-25', '2024/25', '2024-2025', '2024–2025'])
def test_year_formats(year):
    assert qa.detect_curriculum_year(f'Economics requirements {year}?') == '2024-25'


@pytest.mark.asyncio
async def test_combined_question_does_not_use_single_programme_cache(db):
    question = 'What are the core course requirements for an Economics major and a Statistics minor?'
    result = await qa.answer_question(db, question)
    assert result['source_mode'] == 'cached'
    assert 'Statistics minor' in result['answer']
    assert {c['programme'] for c in result['citations']} == {'Economics', 'Statistics'}
    assert all(c['is_demo'] for c in result['citations'])


@pytest.mark.asyncio
async def test_similar_but_different_requirement_is_not_cached(db):
    assert await qa.match_cached_answer(db, 'What are the assessment requirements for an Economics major?', '2025-26') is None


@pytest.mark.asyncio
async def test_stale_cache_is_not_served(db):
    question = 'What are the core course requirements for an Economics major?'
    assert await qa.match_cached_answer(db, question, '2025-26')
    chunk = await db.get(Curriculum_chunks, 1)
    chunk.content = 'Corrected source passage.'
    await db.commit()
    assert await qa.match_cached_answer(db, question, '2025-26') is None


@pytest.mark.asyncio
async def test_old_year_does_not_reuse_latest_answer(db, monkeypatch):
    live = AsyncMock(side_effect=RuntimeError('Offline test'))
    monkeypatch.setattr(qa, 'generate_grounded_answer', live)
    result = await qa.answer_question(db, 'What are Economics major requirements in 2024-2025?')
    assert result['curriculum_year'] == '2024-25'
    assert result['source_mode'] != 'cached'
    assert all(c['curriculum_year'] == '2024-25' for c in result['citations'])


@pytest.mark.asyncio
async def test_unknown_course_with_known_programme_refuses(db, monkeypatch):
    live = AsyncMock()
    monkeypatch.setattr(qa, 'generate_grounded_answer', live)
    result = await qa.answer_question(db, 'What are the Economics major prerequisites for ECON9999?')
    assert result['intent'] == 'out_of_corpus'
    assert result['coverage']['missing_codes'] == ['ECON9999']
    live.assert_not_called()


@pytest.mark.asyncio
@pytest.mark.parametrize('programme', ['Medicine', 'Global Business'])
async def test_unknown_programme_does_not_pass_on_generic_words(db, monkeypatch, programme):
    live = AsyncMock()
    monkeypatch.setattr(qa, 'generate_grounded_answer', live)
    result = await qa.answer_question(db, f'What are the requirements for a major in {programme}?')
    assert result['intent'] == 'out_of_corpus'
    assert result['source_mode'] == 'rule'
    live.assert_not_called()


@pytest.mark.asyncio
@pytest.mark.parametrize('status,intent,covered', [('full', 'normal', True), ('partial', 'normal', False), ('not_covered', 'out_of_corpus', False)])
async def test_live_coverage_is_preserved(db, monkeypatch, status, intent, covered):
    monkeypatch.setattr(qa, 'generate_grounded_answer', AsyncMock(return_value={
        'answer': 'Source-based response', 'citations': [], 'coverage': status,
    }))
    result = await qa.answer_question(db, 'Economics major requirements', prefer_cached=False)
    assert result['intent'] == intent
    assert result['coverage']['covered'] is covered
    assert result['coverage']['answer_coverage'] == status


@pytest.mark.asyncio
@pytest.mark.parametrize('used', [[], [99], [True], '1'])
async def test_invalid_live_citations_are_rejected(monkeypatch, used):
    client = SimpleNamespace(gentxt=AsyncMock(return_value=SimpleNamespace(content=json.dumps({
        'answer': 'Unsupported answer', 'coverage': 'full', 'used_citations': used,
    }), usage=None)))
    monkeypatch.setattr(qa, 'AIHubService', lambda: client)
    with pytest.raises(ValueError):
        await qa.generate_grounded_answer('Economics?', [{'content': 'Fixture'}], '2025-26', {})


@pytest.mark.parametrize('mode', ['live', 'cached'])
def test_normal_answer_needs_manual_factual_review(mode):
    assert qa.judge_case('normal', mode, {'covered': True}, 'Normal query')[0] == 'warn'
    assert qa.judge_case('normal', mode, {'covered': False}, 'Normal query')[0] == 'warn'


def test_wrong_refusal_category_fails():
    assert qa.judge_case('irrelevant', 'rule', {}, 'Administrative action request')[0] == 'fail'
    assert qa.judge_case('administrative', 'rule', {}, 'Administrative action request')[0] == 'pass'
