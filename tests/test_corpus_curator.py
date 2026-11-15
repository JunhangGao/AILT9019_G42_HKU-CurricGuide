"""End-to-end DB contracts for curator imports, including restart preservation."""
import base64
import json
from unittest.mock import AsyncMock

import httpx
import pymupdf
import pytest
from fastapi import FastAPI
from pydantic import ValidationError
from sqlalchemy import func,select

from test_official_corpus import bundle, official_db
from core.database import get_db
from models.cached_answers import Cached_answers
from models.curriculum_chunks import Curriculum_chunks
from models.curriculum_sources import Curriculum_sources
from schemas.corpus import CorpusSaveRequest,CorpusPreviewRequest
from services.corpus_curator import CuratorError,preview_content,save_source,get_source,delete_source
from services.corpus_import import import_bundle
from services import curriculum_qa as qa


def import_request(**overrides):
    payload={'metadata':{'title':'Computer Science minor — test','faculty':'School of Computing and Data Science',
      'programme':'Computer Science','programme_type':'minor','curriculum_year':'2025-26',
      'source_url':'https://csai.cds.hku.hk/test.pdf','source_type':'pdf','notes':'Test-only factual notes','content_kind':'curated'},
      'passages':[{'section':'Minor credits','content':'Computer Science minor: 42 credits, including 18 core and 24 elective credits.','keywords':''},
                  {'section':'Minor core','content':'Core courses: COMP1117, COMP2113 and COMP2118, each worth 6 credits.','keywords':''}],
      'confirmed':True}
    payload.update(overrides)
    return CorpusSaveRequest.model_validate(payload)


async def add(db,request=None):
    result=await save_source(db,request or import_request())
    await db.commit()
    return result


@pytest.mark.asyncio
async def test_text_import_is_queryable_with_cs_alias_and_one_year(official_db,monkeypatch):
    added=await add(official_db)
    detail=await get_source(official_db,added['source_id'])
    assert detail['editable'] and len(detail['passages'])==2
    live=AsyncMock(return_value={'answer':'42 credits from imported text','citations':[],'coverage':'full'})
    monkeypatch.setattr(qa,'generate_grounded_answer',live)
    result=await qa.answer_question(official_db,'What are the requirements for a CS minor?',prefer_cached=False)
    assert result['source_mode']=='live'
    assert any(p['source_id']==added['source_id'] for p in live.call_args.args[1])
    assert all(p['programme']=='Computer Science' for p in live.call_args.args[1])
    old=await qa.answer_question(official_db,'CS minor requirements in 2024-25',prefer_cached=False)
    assert old['intent']=='out_of_corpus'


@pytest.mark.asyncio
async def test_import_duplicate_is_idempotent(official_db):
    first=await add(official_db)
    second=await add(official_db)
    assert second['status']=='unchanged' and second['source_id']==first['source_id']
    assert await official_db.scalar(select(func.count()).select_from(Curriculum_chunks).where(Curriculum_chunks.source_id==first['source_id']))==2


@pytest.mark.asyncio
async def test_changed_duplicate_requires_explicit_edit(official_db):
    await add(official_db)
    changed=import_request();changed.passages[0].content='A different statement for explicit edit testing.'
    with pytest.raises(CuratorError,match='already registered'):
        await save_source(official_db,changed)
    await official_db.rollback()


@pytest.mark.asyncio
async def test_seed_restart_preserves_imported_source_and_passages(official_db,bundle):
    added=await add(official_db)
    original=await get_source(official_db,added['source_id'])
    await official_db.commit()
    async with official_db.begin():result=await import_bundle(official_db,bundle)
    assert result['changed'] is False and result['preserved_sources']==1
    assert (await get_source(official_db,added['source_id']))['passages']==original['passages']


@pytest.mark.asyncio
async def test_seed_bundle_update_does_not_delete_curator_work(official_db,bundle):
    added=await add(official_db)
    changed=bundle.model_copy(deep=True);changed.sources[0].chunks[0].content+=' Revised bundle note.'
    async with official_db.begin():result=await import_bundle(official_db,changed)
    assert result['changed'] and result['preserved_sources']==1
    assert len((await get_source(official_db,added['source_id']))['passages'])==2


@pytest.mark.asyncio
async def test_update_syncs_chunk_metadata_and_invalidates_related_cache_only(official_db):
    added=await add(official_db)
    detail=await get_source(official_db,added['source_id'])
    official_db.add(Cached_answers(question='CS cached fixture',category='normal',intent='normal',answer='old',curriculum_year='2025-26',
      citations=json.dumps([{'source_title':detail['metadata']['title'],'source_url':detail['metadata']['source_url'],'curriculum_year':'2025-26'}])))
    await official_db.commit()
    changed=import_request(source_id=added['source_id'],expected_revision=detail['revision'])
    changed.metadata.curriculum_year='2024-25'
    changed.metadata.programme='Computer Science revised'
    result=await add(official_db,changed)
    assert result['invalidated_cached_answers']==1
    assert await official_db.scalar(select(func.count()).select_from(Cached_answers))==7
    chunks=list((await official_db.scalars(select(Curriculum_chunks).where(Curriculum_chunks.source_id==added['source_id']))).all())
    assert all(p.curriculum_year=='2024-25' and p.programme=='Computer Science revised' for p in chunks)


@pytest.mark.asyncio
async def test_delete_removes_passages_and_references_atomically(official_db):
    added=await add(official_db);detail=await get_source(official_db,added['source_id'])
    official_db.add(Cached_answers(question='Deleted source cache',category='normal',intent='normal',answer='old',curriculum_year='2025-26',
        citations=json.dumps([{'source_url':detail['metadata']['source_url'],'curriculum_year':'2025-26'}])))
    await official_db.commit()
    result=await delete_source(official_db,added['source_id'],detail['revision']);await official_db.commit()
    assert result['deleted']
    assert result['invalidated_cached_answers']==1
    assert await official_db.scalar(select(func.count()).select_from(Cached_answers))==7
    assert await official_db.get(Curriculum_sources,added['source_id']) is None
    assert await official_db.scalar(select(func.count()).select_from(Curriculum_chunks).where(Curriculum_chunks.source_id==added['source_id']))==0


@pytest.mark.asyncio
async def test_stale_revision_cannot_overwrite_newer_import(official_db):
    added=await add(official_db);detail=await get_source(official_db,added['source_id'])
    changed=import_request(source_id=added['source_id'],expected_revision=detail['revision']);changed.metadata.notes='New note'
    await add(official_db,changed)
    with pytest.raises(CuratorError,match='changed'):
        await save_source(official_db,import_request(source_id=added['source_id'],expected_revision=detail['revision']))
    await official_db.rollback()


@pytest.mark.asyncio
async def test_bundled_sources_are_read_only(official_db):
    detail=await get_source(official_db,1)
    assert not detail['editable']
    with pytest.raises(CuratorError,match='read-only'):
        await delete_source(official_db,1,detail['revision'])


@pytest.mark.parametrize('field,value',[('curriculum_year','2025-28'),('source_url','https://hku.hk.attacker.example/file'),('source_url','javascript:alert(1)')])
def test_invalid_metadata_is_rejected(field,value):
    request=import_request().model_dump();request['metadata'][field]=value
    with pytest.raises(ValidationError):CorpusSaveRequest.model_validate(request)


def test_confirmation_and_real_passages_are_required():
    with pytest.raises(ValidationError):import_request(confirmed=False)
    with pytest.raises(ValidationError):import_request(passages=[])


def test_paste_preview_contains_actual_text():
    result=preview_content(CorpusPreviewRequest(input_type='text',text='Computer Science minor requires 42 credits.\nThe relevant admission year is 2025-26.'))
    assert '42 credits' in result['passages'][0]['content']
    assert result['file_sha256'] and result['page_count'] is None


def pdf_request(data,**options):
    return CorpusPreviewRequest(input_type='pdf',file_base64=base64.b64encode(data).decode(),**options)


def test_pdf_preview_uses_only_selected_pages():
    with pymupdf.open() as doc:
        doc.new_page().insert_text((72,72),'FIRST PAGE unrelated material')
        doc.new_page().insert_text((72,72),'Computer Science minor: 42 credits for 2025-26.')
        data=doc.tobytes()
    result=preview_content(pdf_request(data,first_page=2,last_page=2))
    assert result['page_count']==2
    assert all('FIRST PAGE' not in p['content'] and p['section'].startswith('PDF page 2') for p in result['passages'])
    assert '42 credits' in result['passages'][0]['content']


@pytest.mark.parametrize('data',[b'not a pdf',b'%PDF-invalid'])
def test_invalid_pdf_is_rejected(data):
    with pytest.raises(CuratorError):preview_content(pdf_request(data))


def test_pdf_size_and_scanned_or_empty_pages_are_rejected():
    with pytest.raises(CuratorError,match='5 MB'):
        preview_content(pdf_request(b'%PDF-'+b'x'*(5*1024*1024)))
    with pymupdf.open() as doc:
        doc.new_page();data=doc.tobytes()
    with pytest.raises(CuratorError,match='No readable'):
        preview_content(pdf_request(data))


def test_encrypted_pdf_requires_an_unlocked_copy():
    with pymupdf.open() as doc:
        doc.new_page().insert_text((72,72),'Protected test PDF content')
        data=doc.tobytes(encryption=pymupdf.PDF_ENCRYPT_AES_128,user_pw='fixture',owner_pw='owner')
    with pytest.raises(CuratorError,match='Password-protected'):
        preview_content(pdf_request(data))


def test_out_of_range_pdf_pages_are_rejected():
    with pymupdf.open() as doc:
        doc.new_page().insert_text((72,72),'One test page with readable text')
        data=doc.tobytes()
    with pytest.raises(CuratorError,match='Page range'):
        preview_content(pdf_request(data,first_page=2,last_page=2))


def test_programme_alias_followed_by_year_is_not_a_course_code():
    assert qa._course_codes('CS 2025-26 minor requirements')==[]
    assert qa._course_codes('BEcon 2025-26 requirements')==[]
    assert qa._course_codes('CS9999')==['CS9999']
    assert qa._course_codes('CS 9999')==['CS9999']


@pytest.mark.asyncio
async def test_unrelated_materials_science_is_not_covered_by_cs(official_db):
    await add(official_db)
    result=await qa.answer_question(official_db,'What are the requirements for a Materials Science minor?')
    assert result['intent']=='out_of_corpus'


@pytest.mark.asyncio
async def test_live_generation_does_not_hold_a_db_transaction(official_db,monkeypatch):
    async def generate(*args):
        assert not official_db.in_transaction()
        return {'answer':'Source-grounded fixture','citations':[],'coverage':'full'}
    monkeypatch.setattr(qa,'generate_grounded_answer',generate)
    result=await qa.answer_question(official_db,'Economics major requirements',prefer_cached=False)
    assert result['source_mode']=='live'


@pytest.mark.asyncio
async def test_http_import_rolls_back_if_save_fails_after_flush(official_db,monkeypatch):
    from routers import corpus_curator as routes
    app=FastAPI();app.include_router(routes.router)
    async def dependency():yield official_db
    app.dependency_overrides[get_db]=dependency
    real_save=routes.save_source
    async def failing_save(db,request):
        await real_save(db,request)
        raise RuntimeError('forced failure after staged insert')
    monkeypatch.setattr(routes,'save_source',failing_save)
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app,raise_app_exceptions=False),base_url='http://test') as client:
        response=await client.post('/api/v1/curriculum/corpus/import',json=import_request().model_dump())
    assert response.status_code==500
    assert await official_db.scalar(select(func.count()).select_from(Curriculum_sources))==6
    assert await official_db.scalar(select(func.count()).select_from(Curriculum_chunks))==23
