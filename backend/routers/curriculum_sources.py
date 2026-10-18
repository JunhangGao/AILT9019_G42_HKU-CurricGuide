import json
import logging
from typing import List, Optional

from datetime import datetime, date

from fastapi import APIRouter, Body, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from core.database import get_db
from services.curriculum_sources import Curriculum_sourcesService

# Set up logging
logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/entities/curriculum_sources", tags=["curriculum_sources"])


# ---------- Pydantic Schemas ----------
class Curriculum_sourcesData(BaseModel):
    """Entity data schema (for create/update)"""
    title: str
    faculty: str
    programme: str
    programme_type: str
    curriculum_year: str
    source_url: str
    source_type: str = None
    is_demo: bool = None
    notes: str = None


class Curriculum_sourcesUpdateData(BaseModel):
    """Update entity data (partial updates allowed)"""
    title: Optional[str] = None
    faculty: Optional[str] = None
    programme: Optional[str] = None
    programme_type: Optional[str] = None
    curriculum_year: Optional[str] = None
    source_url: Optional[str] = None
    source_type: Optional[str] = None
    is_demo: Optional[bool] = None
    notes: Optional[str] = None


class Curriculum_sourcesResponse(BaseModel):
    """Entity response schema"""
    id: int
    title: str
    faculty: str
    programme: str
    programme_type: str
    curriculum_year: str
    source_url: str
    source_type: Optional[str] = None
    is_demo: Optional[bool] = None
    notes: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class Curriculum_sourcesListResponse(BaseModel):
    """List response schema"""
    items: List[Curriculum_sourcesResponse]
    total: int
    skip: int
    limit: int


class Curriculum_sourcesBatchCreateRequest(BaseModel):
    """Batch create request"""
    items: List[Curriculum_sourcesData]


class Curriculum_sourcesBatchUpdateItem(BaseModel):
    """Batch update item"""
    id: int
    updates: Curriculum_sourcesUpdateData


class Curriculum_sourcesBatchUpdateRequest(BaseModel):
    """Batch update request"""
    items: List[Curriculum_sourcesBatchUpdateItem]


class Curriculum_sourcesBatchDeleteRequest(BaseModel):
    """Batch delete request"""
    ids: List[int]


# ---------- Routes ----------
@router.get("", response_model=Curriculum_sourcesListResponse)
async def query_curriculum_sourcess(
    query: str = Query(None, description='Query conditions as JSON, e.g. {"id":2} or {"id":{"$gte":2}}'),
    sort: str = Query(None, description="Sort field (prefix with '-' for descending)"),
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(20, ge=1, le=2000, description="Max number of records to return"),
    fields: str = Query(None, description="Comma-separated list of fields to return"),
    db: AsyncSession = Depends(get_db),
):
    """Query curriculum_sourcess with filtering, sorting, and pagination"""
    logger.debug(f"Querying curriculum_sourcess: query={query}, sort={sort}, skip={skip}, limit={limit}, fields={fields}")
    
    service = Curriculum_sourcesService(db)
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
        logger.debug(f"Found {result['total']} curriculum_sourcess")
        return result
    except HTTPException:
        raise
    except ValueError as e:
        logger.warning(f"Invalid curriculum_sources query: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error querying curriculum_sourcess: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@router.get("/all", response_model=Curriculum_sourcesListResponse)
async def query_curriculum_sourcess_all(
    query: str = Query(None, description='Query conditions as JSON, e.g. {"id":2} or {"id":{"$gte":2}}'),
    sort: str = Query(None, description="Sort field (prefix with '-' for descending)"),
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(20, ge=1, le=2000, description="Max number of records to return"),
    fields: str = Query(None, description="Comma-separated list of fields to return"),
    db: AsyncSession = Depends(get_db),
):
    # Query curriculum_sourcess with filtering, sorting, and pagination without user limitation
    logger.debug(f"Querying curriculum_sourcess: query={query}, sort={sort}, skip={skip}, limit={limit}, fields={fields}")

    service = Curriculum_sourcesService(db)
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
        logger.debug(f"Found {result['total']} curriculum_sourcess")
        return result
    except HTTPException:
        raise
    except ValueError as e:
        logger.warning(f"Invalid curriculum_sources query: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error querying curriculum_sourcess: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@router.get("/{id}", response_model=Curriculum_sourcesResponse)
async def get_curriculum_sources(
    id: int,
    fields: str = Query(None, description="Comma-separated list of fields to return"),
    db: AsyncSession = Depends(get_db),
):
    """Get a single curriculum_sources by ID"""
    logger.debug(f"Fetching curriculum_sources with id: {id}, fields={fields}")
    
    service = Curriculum_sourcesService(db)
    try:
        result = await service.get_by_id(id)
        if not result:
            logger.warning(f"Curriculum_sources with id {id} not found")
            raise HTTPException(status_code=404, detail="Curriculum_sources not found")
        
        return result
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching curriculum_sources {id}: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@router.post("", response_model=Curriculum_sourcesResponse, status_code=201)
async def create_curriculum_sources(
    data: Curriculum_sourcesData,
    db: AsyncSession = Depends(get_db),
):
    """Create a new curriculum_sources"""
    logger.debug(f"Creating new curriculum_sources with data: {data}")
    
    service = Curriculum_sourcesService(db)
    try:
        result = await service.create(data.model_dump())
        if not result:
            raise HTTPException(status_code=400, detail="Failed to create curriculum_sources")
        
        logger.info(f"Curriculum_sources created successfully with id: {result.id}")
        return result
    except ValueError as e:
        logger.error(f"Validation error creating curriculum_sources: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error creating curriculum_sources: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@router.post("/batch", response_model=List[Curriculum_sourcesResponse], status_code=201)
async def create_curriculum_sourcess_batch(
    request: Curriculum_sourcesBatchCreateRequest,
    db: AsyncSession = Depends(get_db),
):
    """Create multiple curriculum_sourcess in a single request"""
    logger.debug(f"Batch creating {len(request.items)} curriculum_sourcess")
    
    service = Curriculum_sourcesService(db)
    results = []
    
    try:
        for item_data in request.items:
            result = await service.create(item_data.model_dump())
            if result:
                results.append(result)
        
        logger.info(f"Batch created {len(results)} curriculum_sourcess successfully")
        return results
    except Exception as e:
        await db.rollback()
        logger.error(f"Error in batch create: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Batch create failed: {str(e)}")


@router.put("/batch", response_model=List[Curriculum_sourcesResponse])
async def update_curriculum_sourcess_batch(
    request: Curriculum_sourcesBatchUpdateRequest,
    db: AsyncSession = Depends(get_db),
):
    """Update multiple curriculum_sourcess in a single request"""
    logger.debug(f"Batch updating {len(request.items)} curriculum_sourcess")
    
    service = Curriculum_sourcesService(db)
    results = []
    
    try:
        for item in request.items:
            # Only include non-None values for partial updates
            update_dict = {k: v for k, v in item.updates.model_dump().items() if v is not None}
            result = await service.update(item.id, update_dict)
            if result:
                results.append(result)
        
        logger.info(f"Batch updated {len(results)} curriculum_sourcess successfully")
        return results
    except Exception as e:
        await db.rollback()
        logger.error(f"Error in batch update: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Batch update failed: {str(e)}")


@router.put("/{id}", response_model=Curriculum_sourcesResponse)
async def update_curriculum_sources(
    id: int,
    data: Curriculum_sourcesUpdateData,
    db: AsyncSession = Depends(get_db),
):
    """Update an existing curriculum_sources"""
    logger.debug(f"Updating curriculum_sources {id} with data: {data}")

    service = Curriculum_sourcesService(db)
    try:
        # Only include non-None values for partial updates
        update_dict = {k: v for k, v in data.model_dump().items() if v is not None}
        result = await service.update(id, update_dict)
        if not result:
            logger.warning(f"Curriculum_sources with id {id} not found for update")
            raise HTTPException(status_code=404, detail="Curriculum_sources not found")
        
        logger.info(f"Curriculum_sources {id} updated successfully")
        return result
    except HTTPException:
        raise
    except ValueError as e:
        logger.error(f"Validation error updating curriculum_sources {id}: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error updating curriculum_sources {id}: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@router.delete("/batch")
async def delete_curriculum_sourcess_batch(
    request: Curriculum_sourcesBatchDeleteRequest,
    db: AsyncSession = Depends(get_db),
):
    """Delete multiple curriculum_sourcess by their IDs"""
    logger.debug(f"Batch deleting {len(request.ids)} curriculum_sourcess")
    
    service = Curriculum_sourcesService(db)
    deleted_count = 0
    
    try:
        for item_id in request.ids:
            success = await service.delete(item_id)
            if success:
                deleted_count += 1
        
        logger.info(f"Batch deleted {deleted_count} curriculum_sourcess successfully")
        return {"message": f"Successfully deleted {deleted_count} curriculum_sourcess", "deleted_count": deleted_count}
    except Exception as e:
        await db.rollback()
        logger.error(f"Error in batch delete: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Batch delete failed: {str(e)}")


@router.delete("/{id}")
async def delete_curriculum_sources(
    id: int,
    db: AsyncSession = Depends(get_db),
):
    """Delete a single curriculum_sources by ID"""
    logger.debug(f"Deleting curriculum_sources with id: {id}")
    
    service = Curriculum_sourcesService(db)
    try:
        success = await service.delete(id)
        if not success:
            logger.warning(f"Curriculum_sources with id {id} not found for deletion")
            raise HTTPException(status_code=404, detail="Curriculum_sources not found")
        
        logger.info(f"Curriculum_sources {id} deleted successfully")
        return {"message": "Curriculum_sources deleted successfully", "id": id}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting curriculum_sources {id}: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")