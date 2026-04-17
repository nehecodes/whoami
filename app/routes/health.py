from typing import Annotated
from fastapi import APIRouter, Depends
from sqlalchemy import text

from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db

router = APIRouter()


@router.get("health")
async def health(db: Annotated[AsyncSession, Depends(get_db)]):
    status = {"app": "ok"}
    try:
        result = await db.execute(text("SELECT 1"))
        _ = result.scalar()
        status["database"] = "ok"
    except Exception:
        status["database"] = "down"

    return status
