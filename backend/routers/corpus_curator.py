"""Local curator UI endpoints. PDF bytes are parsed transiently, never stored."""
import asyncio

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.concurrency import run_in_threadpool

from core.database import get_db
from schemas.corpus import CorpusPreviewRequest, CorpusSaveRequest
from services.corpus_curator import CuratorError, preview_content, get_source, save_source, delete_source

router = APIRouter(prefix='/api/v1/curriculum/corpus',tags=['corpus curator'])
_WRITE_GATE = asyncio.Lock()


@router.post('/preview')
async def preview(request: CorpusPreviewRequest):
    try:
        return await run_in_threadpool(preview_content,request)
    except CuratorError as error:
        raise HTTPException(status_code=error.status_code,detail=str(error)) from error


@router.get('/sources/{source_id}')
async def detail(source_id: int,db: AsyncSession=Depends(get_db)):
    try:
        return await get_source(db,source_id)
    except CuratorError as error:
        raise HTTPException(status_code=error.status_code,detail=str(error)) from error


@router.post('/import')
async def import_source(request: CorpusSaveRequest,db: AsyncSession=Depends(get_db)):
    async with _WRITE_GATE:
        try:
            result = await save_source(db,request)
            await db.commit()
            return result
        except CuratorError as error:
            await db.rollback()
            raise HTTPException(status_code=error.status_code,detail=str(error)) from error
        except Exception:
            await db.rollback()
            raise


@router.delete('/sources/{source_id}')
async def remove(source_id: int, expected_revision: str=Query(min_length=1),db: AsyncSession=Depends(get_db)):
    async with _WRITE_GATE:
        try:
            result = await delete_source(db,source_id,expected_revision)
            await db.commit()
            return result
        except CuratorError as error:
            await db.rollback()
            raise HTTPException(status_code=error.status_code,detail=str(error)) from error
        except Exception:
            await db.rollback()
            raise
