import logging
import uuid7
from typing import Annotated, Union, Optional
from fastapi import APIRouter, status, Depends, Query
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession
from app.utils.utils import validate_name
from app.database import get_db
from app.services import agify, genderize, nationalize, db_service
from app.schemas.data_schema import (
    ProfileCreate,
    SuccessResponse,
    SuccessExistsResponse,
    ListResponse,
    ErrorResponse,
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
    country_id: Optional[str] = Query(default=None),
):
    response = await db_service.get_profiles(
        db=db, name=name, gender=gender, age_group=age_group, country_id=country_id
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
    response_model=Union[SuccessResponse, SuccessExistsResponse, ErrorResponse],
    status_code=status.HTTP_201_CREATED,
)
async def create_profile(
    body: ProfileCreate, db: Annotated[AsyncSession, Depends(get_db)]
):
    name = body.name.strip() if body.name else ""
    try:
        name = validate_name(name)
    except ValueError:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content=ErrorResponse(message="Name not valid").model_dump(),
        )

    response = await db_service.get_profile(name, db)
    if response.get("status") == "success":
        return SuccessExistsResponse(data=response.get("data"))

    try:
        age = await agify.get_age(name)
        if "error" in age:
            return JSONResponse(
                status_code=status.HTTP_502_BAD_GATEWAY,
                content=ErrorResponse(
                    message="Agify returned an invalid response"
                ).model_dump(),
            )

        gender = await genderize.get_gender(name)
        if "error" in gender:
            return JSONResponse(
                status_code=status.HTTP_502_BAD_GATEWAY,
                content=ErrorResponse(
                    message="Genderize returned an invalid response"
                ).model_dump(),
            )

        nationality = await nationalize.get_nationality(name)
        if "error" in nationality:
            return JSONResponse(
                status_code=status.HTTP_502_BAD_GATEWAY,
                content=ErrorResponse(
                    message="Nationalize returned an invalid response"
                ).model_dump(),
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

    except Exception:
        logger.debug("An error occurred", exc_info=True)
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponse(message="Some error occurred").model_dump(),
        )


@router.delete("/profiles/{profile_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_profile(
    profile_id: UUID, db: Annotated[AsyncSession, Depends(get_db)]
):
    await db_service.delete_profile(profile_id, db)
    return
