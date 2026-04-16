import logging
import uuid7
from typing import Annotated, Union, Optional
from fastapi import APIRouter, HTTPException, status, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from app.utils.utils import validate_name
from app.database import get_db
from app.services import agify, genderize, nationalize, db_service
from app.schemas.data_schema import (
    ProfileCreate,
    SuccessResponse,
    SuccessExistsResponse,
    ListResponse,
)
from datetime import datetime, timezone
from uuid import UUID

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("/profiles", response_model=ListResponse)
async def get_profiles(
    db: Annotated[AsyncSession, Depends(get_db)],
    name: Optional[str] = Query(default=None),
    gender: Optional[str] = Query(default=None),
    age_group: Optional[str] = Query(default=None),
):
    response = await db_service.get_profiles(
        db=db,
        name=name,
        gender=gender,
        age_group=age_group,
    )
    return response


@router.get("/profiles/{profile_id}", response_model=SuccessResponse)
async def get_profile(
    profile_id: UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """Get a profile by ID"""
    response = await db_service.get_db_profile(profile_id, db)
    return response


@router.post(
    "/profiles",
    response_model=Union[SuccessResponse, SuccessExistsResponse],
    status_code=status.HTTP_201_CREATED,
)
async def create_profile(
    body: ProfileCreate, db: Annotated[AsyncSession, Depends(get_db)]
):
    name = body.name.strip() if body.name else ""
    try:
        name = validate_name(name)
    except ValueError:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail="Name not valid")

    response = await db_service.get_profile(name, db)
    if response.get("status") == "success":
        return SuccessExistsResponse(data=response.get("data"))

    try:
        age = await agify.get_age(name)
        if "error" in age:
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail="Agify returned an invalid response",
            )
        gender = await genderize.get_gender(name)
        if "error" in gender:
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail="Genderize returned an invalid response",
            )
        nationality = await nationalize.get_nationality(name)
        if "error" in nationality:
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail="Nationalize returned an invalid response",
            )
        result = {
            "id": uuid7.create(),
            **gender,
            **age,
            **nationality,
            "created_at": datetime.now(timezone.utc),
        }
        await db_service.post_profile(result, db)
        return SuccessResponse(data=result)
    except HTTPException:
        raise
    except Exception:
        logger.debug("An error occurred", exc_info=True)

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Some error occurred",
        )


@router.delete("/profiles/{profile_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_profile(
    profile_id: UUID, db: Annotated[AsyncSession, Depends(get_db)]
):
    await db_service.delete_profile(profile_id, db)
    return
