from datetime import datetime, timezone

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class CropCriteria(Base):
    __tablename__ = "crop_criteria"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    crop_key: Mapped[str] = mapped_column(String(64), unique=True, index=True, nullable=False)
    crop_label: Mapped[str] = mapped_column(String(128), nullable=False)
    ph_s1_min: Mapped[float | None] = mapped_column(Float, nullable=True)
    ph_s1_max: Mapped[float | None] = mapped_column(Float, nullable=True)
    ph_s2_min: Mapped[float | None] = mapped_column(Float, nullable=True)
    ph_s2_max: Mapped[float | None] = mapped_column(Float, nullable=True)
    ph_s3_min: Mapped[float | None] = mapped_column(Float, nullable=True)
    ph_s3_max: Mapped[float | None] = mapped_column(Float, nullable=True)

    n_s1_min: Mapped[float | None] = mapped_column(Float, nullable=True)
    n_s2_min: Mapped[float | None] = mapped_column(Float, nullable=True)
    n_s3_min: Mapped[float | None] = mapped_column(Float, nullable=True)

    p_s1_min: Mapped[float | None] = mapped_column(Float, nullable=True)
    p_s2_min: Mapped[float | None] = mapped_column(Float, nullable=True)
    p_s3_min: Mapped[float | None] = mapped_column(Float, nullable=True)

    k_s1_min: Mapped[float | None] = mapped_column(Float, nullable=True)
    k_s2_min: Mapped[float | None] = mapped_column(Float, nullable=True)
    k_s3_min: Mapped[float | None] = mapped_column(Float, nullable=True)

    source_reference: Mapped[str] = mapped_column(
        String(255), nullable=False, default="Input Pengguna / Pakar"
    )
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_by_user_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("users.id"), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )


class CropInteraction(Base):
    __tablename__ = "crop_interactions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    area_id: Mapped[int] = mapped_column(Integer, index=True, nullable=False)
    user_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("users.id"), nullable=True)
    crop_key: Mapped[str] = mapped_column(String(64), nullable=False)
    crop_label: Mapped[str] = mapped_column(String(128), nullable=False)
    suitability_class: Mapped[str] = mapped_column(String(8), nullable=False)
    limiting_factors: Mapped[str] = mapped_column(String(255), nullable=False, default="")
    user_note: Mapped[str | None] = mapped_column(Text, nullable=True)
    ai_response: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
