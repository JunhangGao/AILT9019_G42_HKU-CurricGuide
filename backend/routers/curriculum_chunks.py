import json
import logging
from typing import List, Optional

from datetime import datetime, date

from fastapi import APIRouter, Body, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from core.database import get_db
from services.curriculum_chunks import Curriculum_chunksService

# Set up logging
logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/entities/curriculum_chunks", tags=["curriculum_chunks"])


# ---------- Pydantic Schemas ----------
class Curriculum_chunksData(BaseModel):
    """Entity data schema (for create/update)"""
    source_id: int
    section: str = None
    content: str
    curriculum_year: str
    faculty: str = None
    programme: str = None
    programme_type: str = None
    keywords: str = None


class Curriculum_chunksUpdateData(BaseModel):
    """Update entity data (partial updates allowed)"""
    source_id: Optional[int] = None
    section: Optional[str] = None
    content: Optional[str] = None
    curriculum_year: Optional[str] = None
    faculty: Optional[str] = None
    programme: Optional[str] = None
    programme_type: Optional[str] = None
    keywords: Optional[str] = None


class Curriculum_chunksResponse(BaseModel):
    """Entity response schema"""
    id: int
    source_id: int
    section: Optional[str] = None
    content: str
    curriculum_year: str
    faculty: Optional[str] = None
    programme: Optional[str] = None
    programme_type: Optional[str] = None
    keywords: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class Curriculum_chunksListResponse(BaseModel):
    """List response schema"""
    items: List[Curriculum_chunksResponse]
    total: int
    skip: int
    limit: int


class Curriculum_chunksBatchCreateRequest(BaseModel):
    """Batch create request"""
    items: List[Curriculum_chunksData]


class Curriculum_chunksBatchUpdateItem(BaseModel):
    """Batch update item"""
    id: int
    updates: Curriculum_chunksUpdateData


class Curriculum_chunksBatchUpdateRequest(BaseModel):
    """Batch update request"""
    items: List[Curriculum_chunksBatchUpdateItem]


class Curriculum_chunksBatchDeleteRequest(BaseModel):
    """Batch delete request"""
    ids: List[int]


# ---------- Routes ----------
@router.get("", response_model=Curriculum_chunksListResponse)
async def query_curriculum_chunkss(
    query: str = Query(None, description='Query conditions as JSON, e.g. {"id":2} or {"id":{"$gte":2}}'),
    sort: str = Query(None, description="Sort field (prefix with '-' for descending)"),
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(20, ge=1, le=2000, description="Max number of records to return"),
    fields: str = Query(None, description="Comma-separated list of fields to return"),
    db: AsyncSession = Depends(get_db),
):
    """Query curriculum_chunkss with filtering, sorting, and pagination"""
    logger.debug(f"Querying curriculum_chunkss: query={query}, sort={sort}, skip={skip}, limit={limit}, fields={fields}")
    
    service = Curriculum_chunksService(db)
    try:
        # Parse query JSON if provided
        query_dict = None
        if query:
            try:
                query_dict = json.loads(query)
            except json.JSONDecodeError:
                raise HTTPException(status_code=400, detail="Invalid query JSON format")
        
        result = await service.get_list(
            skip=skip, 
            limit=limit,
            query_dict=query_dict,
            sort=sort,
        )
        logger.debug(f"Found {result['total']} curriculum_chunkss")
        return result
    except HTTPException:
        raise
    except ValueError as e:
        logger.warning(f"Invalid curriculum_chunks query: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error querying curriculum_chunkss: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@router.get("/all", response_model=Curriculum_chunksListResponse)
async def query_curriculum_chunkss_all(
    query: str = Query(None, description='Query conditions as JSON, e.g. {"id":2} or {"id":{"$gte":2}}'),
    sort: str = Query(None, description="Sort field (prefix with '-' for descending)"),
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(20, ge=1, le=2000, description="Max number of records to return"),
    fields: str = Query(None, description="Comma-separated list of fields to return"),
    db: AsyncSession = Depends(get_db),
):
    # Query curriculum_chunkss with filtering, sorting, and pagination without user limitation
    logger.debug(f"Querying curriculum_chunkss: query={query}, sort={sort}, skip={skip}, limit={limit}, fields={fields}")

    service = Curriculum_chunksService(db)
    try:
        # Parse query JSON if provided
        query_dict = None
        if query:
            try:
                query_dict = json.loads(query)
            except json.JSONDecodeError:
                raise HTTPException(status_code=400, detail="Invalid query JSON format")

        result = await service.get_list(
            skip=skip,
            limit=limit,
            query_dict=query_dict,
            sort=sort
        )
        logger.debug(f"Found {result['total']} curriculum_chunkss")
        return result
    except HTTPException:
        raise
    except ValueError as e:
        logger.warning(f"Invalid curriculum_chunks query: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error querying curriculum_chunkss: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@router.get("/{id}", response_model=Curriculum_chunksResponse)
async def get_curriculum_chunks(
    id: int,
    fields: str = Query(None, description="Comma-separated list of fields to return"),
    db: AsyncSession = Depends(get_db),
):
    """Get a single curriculum_chunks by ID"""
    logger.debug(f"Fetching curriculum_chunks with id: {id}, fields={fields}")
    
    service = Curriculum_chunksService(db)
    try:
        result = await service.get_by_id(id)
        if not result:
            logger.warning(f"Curriculum_chunks with id {id} not found")
            raise HTTPException(status_code=404, detail="Curriculum_chunks not found")
        
        return result
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching curriculum_chunks {id}: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@router.post("", response_model=Curriculum_chunksResponse, status_code=201)
async def create_curriculum_chunks(
    data: Curriculum_chunksData,
    db: AsyncSession = Depends(get_db),
):
    """Create a new curriculum_chunks"""
    logger.debug(f"Creating new curriculum_chunks with data: {data}")
    
    service = Curriculum_chunksService(db)
    try:
        result = await service.create(data.model_dump())
        if not result:
            raise HTTPException(status_code=400, detail="Failed to create curriculum_chunks")
        
        logger.info(f"Curriculum_chunks created successfully with id: {result.id}")
        return result
    except ValueError as e:
        logger.error(f"Validation error creating curriculum_chunks: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error creating curriculum_chunks: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@router.post("/batch", response_model=List[Curriculum_chunksResponse], status_code=201)
async def create_curriculum_chunkss_batch(
    request: Curriculum_chunksBatchCreateRequest,
    db: AsyncSession = Depends(get_db),
):
    """Create multiple curriculum_chunkss in a single request"""
    logger.debug(f"Batch creating {len(request.items)} curriculum_chunkss")
    
    service = Curriculum_chunksService(db)
    results = []
    
    try:
        for item_data in request.items:
            result = await service.create(item_data.model_dump())
            if result:
                results.append(result)
        
        logger.info(f"Batch created {len(results)} curriculum_chunkss successfully")
        return results
    except Exception as e:
        await db.rollback()
        logger.error(f"Error in batch create: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Batch create failed: {str(e)}")


@router.put("/batch", response_model=List[Curriculum_chunksResponse])
async def update_curriculum_chunkss_batch(
    request: Curriculum_chunksBatchUpdateRequest,
    db: AsyncSession = Depends(get_db),
):
    """Update multiple curriculum_chunkss in a single request"""
    logger.debug(f"Batch updating {len(request.items)} curriculum_chunkss")
    
    service = Curriculum_chunksService(db)
    results = []
    
    try:
        for item in request.items:
            # Only include non-None values for partial updates
            update_dict = {k: v for k, v in item.updates.model_dump().items() if v is not None}
            result = await service.update(item.id, update_dict)
            if result:
                results.append(result)
        
        logger.info(f"Batch updated {len(results)} curriculum_chunkss successfully")
        return results
    except Exception as e:
        await db.rollback()
        logger.error(f"Error in batch update: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Batch update failed: {str(e)}")


@router.put("/{id}", response_model=Curriculum_chunksResponse)
async def update_curriculum_chunks(
    id: int,
    data: Curriculum_chunksUpdateData,
    db: AsyncSession = Depends(get_db),
):
    """Update an existing curriculum_chunks"""
    logger.debug(f"Updating curriculum_chunks {id} with data: {data}")

    service = Curriculum_chunksService(db)
    try:
        # Only include non-None values for partial updates
        update_dict = {k: v for k, v in data.model_dump().items() if v is not None}
        result = await service.update(id, update_dict)
        if not result:
            logger.warning(f"Curriculum_chunks with id {id} not found for update")
            raise HTTPException(status_code=404, detail="Curriculum_chunks not found")
        
        logger.info(f"Curriculum_chunks {id} updated successfully")
        return result
    except HTTPException:
        raise
    except ValueError as e:
        logger.error(f"Validation error updating curriculum_chunks {id}: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error updating curriculum_chunks {id}: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@router.delete("/batch")
async def delete_curriculum_chunkss_batch(
    request: Curriculum_chunksBatchDeleteRequest,
    db: AsyncSession = Depends(get_db),
):
    """Delete multiple curriculum_chunkss by their IDs"""
    logger.debug(f"Batch deleting {len(request.ids)} curriculum_chunkss")
    
    service = Curriculum_chunksService(db)
    deleted_count = 0
    
    try:
        for item_id in request.ids:
            success = await service.delete(item_id)
            if success:
                deleted_count += 1
        
        logger.info(f"Batch deleted {deleted_count} curriculum_chunkss successfully")
        return {"message": f"Successfully deleted {deleted_count} curriculum_chunkss", "deleted_count": deleted_count}
    except Exception as e:
        await db.rollback()
        logger.error(f"Error in batch delete: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Batch delete failed: {str(e)}")


@router.delete("/{id}")
async def delete_curriculum_chunks(
    id: int,
    db: AsyncSession = Depends(get_db),
):
    """Delete a single curriculum_chunks by ID"""
    logger.debug(f"Deleting curriculum_chunks with id: {id}")
    
    service = Curriculum_chunksService(db)
    try:
        success = await service.delete(id)
        if not success:
            logger.warning(f"Curriculum_chunks with id {id} not found for deletion")
            raise HTTPException(status_code=404, detail="Curriculum_chunks not found")
        
        logger.info(f"Curriculum_chunks {id} deleted successfully")
        return {"message": "Curriculum_chunks deleted successfully", "id": id}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting curriculum_chunks {id}: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")