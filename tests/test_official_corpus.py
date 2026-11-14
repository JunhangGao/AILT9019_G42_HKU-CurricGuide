"""Integration checks for the curated collection and transactional import."""
import json
from pathlib import Path
from unittest.mock import AsyncMock

import pytest
import pytest_asyncio
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker

from test_curriculum_qa import ROOT
from core.database import Base
from models.curriculum_sources import Curriculum_sources
from models.curriculum_chunks import Curriculum_chunks
from models.cached_answers import Cached_answers
from services.corpus_import import CorpusBundle, import_bundle
from services import curriculum_qa as qa


@pytest.fixture
def bundle():
    return CorpusBundle.model_validate_json((ROOT / 'backend/corpus/hku_focused.json').read_text())


@pytest_asyncio.fixture
async def official_db(bundle):
    engine = create_async_engine('sqlite+aiosqlite:///:memory:')
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    async with async_sessionmaker(engine, expire_on_commit=False)() as db:
        async with db.begin():
            await import_bundle(db, bundle)
        yield db
    await engine.dispose()


@pytest.mark.asyncio
async def test_import_is_idempotent_and_references_real_ids(official_db, bundle):
    before = await official_db.scalar(select(func.count()).select_from(Curriculum_chunks))
    await official_db.rollback()
    async with official_db.begin():
        result = await import_bundle(official_db, bundle)
    assert result['changed'] is False
    assert await official_db.scalar(select(func.count()).select_from(Curriculum_chunks)) == before
    assert not any(c['is_demo'] for c in await qa.load_corpus(official_db, '2025-26'))


@pytest.mark.asyncio
async def test_curated_economics_replaces_wrong_demo_facts(official_db):
    result = await qa.answer_question(official_db, 'What are the core course requirements for an Economics major?')
    assert result['source_mode'] == 'cached'
    assert '78 credits' in result['answer']
    assert 'ECON1210' in result['answer'] and 'ECON2210' in result['answer']
    assert 'ECON1001' not in result['answer']
    assert all(not c['is_demo'] and c['curriculum_year'] == '2025-26' for c in result['citations'])


@pytest.mark.asyncio
async def test_becon_year_one_reference_is_reachable(official_db):
    result = await qa.answer_question(official_db, 'What does the suggested BEcon Year 1 pathway include?')
    assert result['source_mode'] == 'cached'
    assert 'ECON1210' in result['answer']


@pytest.mark.asyncio
async def test_single_programme_does_not_retrieve_other_programme(official_db):
    corpus = await qa.load_corpus(official_db, '2025-26')
    passages, _ = qa.retrieve('What are the requirements for a Statistics minor?', corpus)
    assert all(p['programme'] == 'Statistics' for p in passages)


@pytest.mark.asyncio
async def test_statistics_credits_and_impermissible_combinations(official_db):
    result = await qa.answer_question(official_db, 'What are the requirements for a Statistics minor?')
    assert '48 credits' in result['answer']
    assert '24 introductory-level' in result['answer']
    assert 'SDST2601' in result['answer']
    assert 'Major in Risk Management' in result['answer']


@pytest.mark.asyncio
async def test_real_year_difference_does_not_leak(official_db):
    question = 'What are the requirements for an Economics major in 2024-25?'
    result = await qa.answer_question(official_db, question)
    assert result['curriculum_year'] == '2024-25'
    assert 'STAT1603' in result['answer']
    new = await qa.answer_question(official_db, 'What are the core course requirements for an Economics major?')
    assert 'STAT1603' not in new['answer']


@pytest.mark.asyncio
async def test_unknown_legacy_course_does_not_silently_map(official_db):
    result = await qa.answer_question(official_db, 'What prerequisites do I need before taking ECON2011?')
    assert result['intent'] == 'out_of_corpus'
    assert result['citations'] == []


@pytest.mark.asyncio
@pytest.mark.parametrize('question,year', [('Economics requirements for 2024-25','2025-26'), ('Compare Economics 2024-25 and 2025-26',None)])
async def test_year_conflicts_ask_for_confirmation(official_db, question, year):
    result = await qa.answer_question(official_db, question, curriculum_year=year)
    assert result['coverage']['reason'] == 'year_conflict'
    assert result['source_mode'] == 'rule'


@pytest.mark.asyncio
async def test_combined_retrieval_reserves_both_programmes(official_db):
    corpus = await qa.load_corpus(official_db, '2025-26')
    passages, _ = qa.retrieve('Economics major and Statistics minor requirements', corpus)
    assert {p['programme'] for p in passages} == {'Economics','Statistics'}


@pytest.mark.asyncio
async def test_missing_programme_in_old_year_is_not_filled_from_new_year(official_db):
    result = await qa.answer_question(official_db, 'What are Statistics minor requirements for 2024-25?')
    assert result['intent'] == 'out_of_corpus'


def test_chinese_administrative_request():
    assert qa.classify_intent('请帮我自动注册经济学主修。')[0] == 'administrative'
    assert 'economics' in qa._tokenize('经济学主修需要多少学分？')


def test_year_words_are_not_course_codes():
    assert qa._course_codes('Economics in 2024-25 for 2024 intake 2024 year 2024') == []
    assert qa._course_codes('prerequisites of ECON 2210') == ['ECON2210']


@pytest.mark.asyncio
async def test_demo_import_is_rejected_without_deleting_data(official_db, bundle):
    row = await official_db.get(Curriculum_sources, 1)
    row.is_demo = True
    await official_db.commit()
    with pytest.raises(ValueError, match='DEMO'):
        await import_bundle(official_db, bundle)
    assert await official_db.scalar(select(func.count()).select_from(Curriculum_sources)) == 6


@pytest.mark.asyncio
async def test_failed_import_rolls_back_deleted_and_inserted_rows(official_db, bundle, monkeypatch):
    import services.corpus_import as importer
    changed = bundle.model_copy(deep=True)
    changed.sources[0].chunks[0].content += ' Revised test text.'
    monkeypatch.setattr(importer, '_add_reference_cases', AsyncMock(side_effect=RuntimeError('forced failure')))
    with pytest.raises(RuntimeError):
        async with official_db.begin():
            await importer.import_bundle(official_db, changed)
    result = await qa.answer_question(official_db, 'What are the core course requirements for an Economics major?')
    assert result['source_mode'] == 'cached'
    assert 'Revised test text' not in result['answer']
