from app.database import Base
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import String, Integer, Float, DateTime
from datetime import datetime, UTC
from uuid import UUID
import uuid7


class WhoAmI(Base):
    __tablename__ = "whoami"
    __table_args__ = {"schema": "public"}
    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        index=True,
        primary_key=True,
        nullable=False,
        default=uuid7.create,
    )
    name: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    gender: Mapped[str] = mapped_column(String(10), nullable=False, index=True)
    gender_probability: Mapped[float] = mapped_column(Float, nullable=False)
    sample_size: Mapped[int] = mapped_column(Integer, nullable=False)
    age: Mapped[int] = mapped_column(Integer, nullable=False, index=True)
    age_group: Mapped[str] = mapped_column(String, nullable=False, index=True)
    country_id: Mapped[str] = mapped_column(String, nullable=False, index=True)
    country_probability: Mapped[float] = mapped_column(Float, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=lambda: datetime.now(UTC)
    )
