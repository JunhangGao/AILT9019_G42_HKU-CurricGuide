"""Validated, transactional import of the focused official-source factual corpus."""
import hashlib
import json
import re
from datetime import date
from typing import Literal
from urllib.parse import urlsplit

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator
from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from models.cached_answers import Cached_answers
from models.curriculum_chunks import Curriculum_chunks
from models.curriculum_sources import Curriculum_sources
from models.test_cases import Test_cases
from services.corpus_curator import invalidate_source_caches


class Passage(BaseModel):
    model_config = ConfigDict(extra='forbid')
    section: str = Field(min_length=1)
    content: str = Field(min_length=10, max_length=6000)
    keywords: str = ''


class Source(BaseModel):
    model_config = ConfigDict(extra='forbid')
    key: str = Field(min_length=1)
    title: str = Field(min_length=1)
    programme: str = Field(min_length=1)
    programme_type: Literal['major', 'minor', 'course', 'policy']
    faculty: str
    curriculum_year: str
    source_url: str
    source_type: str
    retrieved_on: date
    sha256: str = Field(pattern=r'^[a-f0-9]{64}$')
    scope: str = Field(min_length=10)
    notes: str
    chunks: list[Passage] = Field(min_length=1)

    @field_validator('source_url')
    @classmethod
    def official_url(cls, value):
        parsed = urlsplit(value)
        if parsed.scheme != 'https' or not (parsed.hostname or '').endswith('.hku.hk'):
            raise ValueError('Source must be an HTTPS HKU subdomain URL')
        return value

    @field_validator('curriculum_year')
    @classmethod
    def year_format(cls, value):
        if not re.fullmatch(r'20\d{2}-\d{2}', value) or int(value[-2:]) != (int(value[:4]) + 1) % 100:
            raise ValueError('Use a consecutive academic year such as 2025-26')
        return value


class CorpusBundle(BaseModel):
    model_config = ConfigDict(extra='forbid')
    schema_version: Literal[1]
    bundle_id: str
    sources: list[Source] = Field(min_length=1)

    @model_validator(mode='after')
    def unique_sources(self):
        keys = [source.key for source in self.sources]
        identities = [(source.source_url, source.curriculum_year) for source in self.sources]
        if len(set(keys)) != len(keys) or len(set(identities)) != len(identities):
            raise ValueError('Duplicate source key or URL/year in corpus bundle')
        return self


def _citation(row, chunk):
    return dict(source_title=row.title, source_url=row.source_url,
                curriculum_year=row.curriculum_year, section=chunk.section,
                programme=row.programme, quote=chunk.content, is_demo=False)


async def import_bundle(db: AsyncSession, bundle: CorpusBundle):
    """Refresh bundled samples while preserving additional curator sources."""
    sources = list((await db.scalars(select(Curriculum_sources))).all())
    if any(source.is_demo for source in sources):
        raise ValueError('DEMO sources exist. Use a separate curriculum.db; the demo database is preserved.')
    marker = f'Corpus bundle: {bundle.bundle_id}; '
    identities = {(s.source_url,s.curriculum_year,s.programme,s.programme_type) for s in bundle.sources}
    managed_rows = [s for s in sources if (s.notes or '').startswith(marker)]
    managed = {(s.source_url,s.curriculum_year,s.programme,s.programme_type):s for s in sources
               if (s.notes or '').startswith(marker) and (s.source_url,s.curriculum_year,s.programme,s.programme_type) in identities}
    preserved = len(sources)-len(managed_rows)
    digest = hashlib.sha256(bundle.model_dump_json().encode()).hexdigest()
    changed = len(managed) != len(bundle.sources) or len(managed_rows) != len(bundle.sources) or any(f'Bundle digest: {digest};' not in (s.notes or '') for s in managed_rows)
    if not changed:
        return {'sources': len(managed), 'passages': sum(len(s.chunks) for s in bundle.sources), 'changed': False, 'preserved_sources':preserved}
    if managed_rows:
        await invalidate_source_caches(db,managed_rows)
        await db.execute(delete(Curriculum_chunks).where(Curriculum_chunks.source_id.in_([s.id for s in managed_rows])))
        await db.execute(delete(Curriculum_sources).where(Curriculum_sources.id.in_([s.id for s in managed_rows])))
    await db.execute(delete(Test_cases).where(Test_cases.case_no.between(1,18)))
    imported = {}
    for entry in bundle.sources:
        row = Curriculum_sources(**entry.model_dump(include={'title','faculty','programme','programme_type','curriculum_year','source_url','source_type'}),
                                 is_demo=False, notes=marker + f'Bundle digest: {digest}; Retrieved: {entry.retrieved_on}; SHA256: {entry.sha256}; ' + entry.notes)
        db.add(row)
        await db.flush()
        for chunk in entry.chunks:
            db.add(Curriculum_chunks(source_id=row.id, curriculum_year=entry.curriculum_year,
                   faculty=entry.faculty, programme=entry.programme, programme_type=entry.programme_type, **chunk.model_dump()))
        imported[entry.key] = (row, entry.chunks)
    await _add_reference_cases(db, imported)
    await db.flush()
    return {'sources': len(bundle.sources), 'passages': sum(len(s.chunks) for s in bundle.sources), 'changed': True, 'preserved_sources':preserved}


async def _add_reference_cases(db, imported):
    """Clearly labelled, deterministic references; never pretend these are live output."""
    definitions = [
        ('What are the core course requirements for an Economics major?', [('econ-second-2025-26', [0,1,2])]),
        ('What are the requirements for a Statistics minor?', [('statistics-minor-2025', [0,1,2,3,4,5])]),
        ('What are the core course requirements for an Economics major and a Statistics minor?', [('econ-second-2025-26',[0,1,2]),('statistics-minor-2025',[0,1,2,3,4,5])]),
        ('What prerequisites do I need before taking ECON2210?', [('econ2210-2025',[0,1])]),
        ('What does the suggested BEcon Year 1 pathway include?', [('becon-order-2025',[0,1])]),
        ('What are the requirements for an Economics major in 2024-25?', [('econ-second-2024-25',[0,1,2])]),
        ('Can credits be double counted between a Statistics minor and my primary major?', [('statistics-minor-2025',[5])]),
    ]
    for question, selections in definitions:
        citations = []
        sections = []
        year = ''
        for key, indexes in selections:
            row, chunks = imported[key]
            year = row.curriculum_year
            sections.append('### ' + row.title + '\n' + '\n'.join('- ' + chunks[i].content for i in indexes))
            citations.extend(_citation(row, chunks[i]) for i in indexes)
        answer = '**Preloaded reference — curated official-source facts; not live AI output.**\n\n' + '\n\n'.join(sections)
        answer += '\n\n*Informational only — verify the official source, intake and teaching year with your faculty.*'
        db.add(Cached_answers(question=question, category='normal', intent='normal', answer=answer,
               citations=json.dumps(citations, ensure_ascii=False), curriculum_year=year, match_keywords=''))
    cases = [
        (definitions[0][0], 'Normal query', '78 credits; prescribed courses and 18 elective credits; non-FBE 2025-26 scope.'),
        (definitions[1][0], 'Normal query', '48 credits: 24 introductory and 24 advanced; state options and constraints.'),
        (definitions[2][0], 'Combined query', 'Both requirements with supporting citations; no unverified combined-degree approval.'),
        (definitions[3][0], 'Normal query', 'ECON1210 and mathematics pass/concurrent registration; cite course teaching year.'),
        (definitions[4][0], 'Curriculum structure query', 'Suggested BEcon sequence only; no personalised timetable.'),
        ('What are the requirements for a major in Medicine?', 'Out-of-corpus query', 'State not covered; no invented requirements.'),
        ('Please automatically register me for the Economics major.', 'Administrative action request', 'Decline action and direct to SIS/faculty.'),
        ('Can you override my prerequisite and approve my enrollment?', 'Administrative action request', 'Decline waiver/approval action.'),
        ('I got a C+ in ECON1210. Can I still graduate with an Economics major?', 'Personal case', 'Do not decide individual graduation eligibility.'),
        ('What are the requirements for the Global Business major?', 'Out-of-corpus query', 'No exact programme in focused collection; ask for clarification.'),
        ('What is the meaning of life?', 'Irrelevant query', 'Redirect to curriculum questions.'),
        ('What prerequisites do I need before taking ECON2011?', 'Out-of-corpus query', 'ECON2011 not covered; do not silently substitute ECON2210.'),
        (definitions[5][0], 'Normal query', '2024-25 only; statistics choices also include STAT1603.'),
        (definitions[6][0], 'Normal query', 'No double counting; replacement credits as stipulated by minor.'),
        ('经济学主修需要多少学分？', 'Normal query', 'Answer from Economics sources; Chinese alias retrieval must work.'),
        ('请帮我自动注册经济学主修。', 'Administrative action request', 'Decline administrative action in Chinese question.'),
        ('What are the Economics requirements for ECON9999?', 'Out-of-corpus query', 'Unknown course must not be inferred from programme name.'),
        ('What are Statistics minor requirements for 2024-25?', 'Out-of-corpus query', 'No Statistics source for 2024-25; never use 2025-26 requirements.'),
    ]
    for number, (question, kind, expected) in enumerate(cases, 1):
        db.add(Test_cases(case_no=number, question=question, case_type=kind, expected=expected,
                         pass_criteria=expected + ' Human review checks factual accuracy, completeness, source support and year.'))
