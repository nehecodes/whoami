from sqlalchemy import select, insert
from sqlalchemy.ext.asyncio import AsyncSession
from app.models import data_model
from uuid import UUID


async def get_profiles(
    db: AsyncSession, name=None, gender=None, age_group=None, country_id=None
):
    query = select(data_model.WhoAmI)

    if name:
        query = query.where(data_model.WhoAmI.name.ilike(f"%{name}%"))
    if gender:
        query = query.where(data_model.WhoAmI.gender.ilike(f"%{gender}%"))
    if age_group:
        query = query.where(data_model.WhoAmI.age_group.ilike(f"%{age_group}%"))
    if country_id:
        query = query.where(data_model.WhoAmI.country_id.ilike(f"%{country_id}%"))

    result = await db.execute(query)
    profiles = result.scalars().all()

    return {
        "status": "success",
        "count": len(profiles),
        "data": profiles,
    }


async def get_profile(name: str, db: AsyncSession):
    result = await db.execute(
        select(data_model.WhoAmI).where(data_model.WhoAmI.name.ilike(f"%{name}%"))
    )
    db_data = result.scalars().first()
    if not db_data:
        return {"status": "not_found"}
    return {"status": "success", "data": db_data}


async def get_db_profile(profile_id: UUID, db: AsyncSession):
    result = await db.execute(
        select(data_model.WhoAmI).where(data_model.WhoAmI.id == profile_id)
    )
    db_data = result.scalars().first()
    if not db_data:
        return {"status": "not_found"}
    return {"status": "success", "data": db_data}


async def post_profile(data: dict, db: AsyncSession):
    stmt = insert(data_model.WhoAmI).values(**data)
    try:
        await db.execute(stmt)
        await db.commit()
    except Exception:
        await db.rollback()
        raise
    return {"status": "success", "data": data}


async def delete_profile(id: UUID, db: AsyncSession):
    result = await db.execute(
        select(data_model.WhoAmI).where(data_model.WhoAmI.id == id)
    )
    profile = result.scalars().first()

    if not profile:
        return {}

    await db.delete(profile)
    await db.commit()
