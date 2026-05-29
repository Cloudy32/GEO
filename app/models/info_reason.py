from datetime import datetime

from sqlalchemy import DateTime, Enum, Float, ForeignKey, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin
from app.models.enums import EmotionalTrigger, InfoCategory, RelevancePeriod


class InfoReason(Base, TimestampMixin):
    __tablename__ = "info_reasons"
    __table_args__ = (
        UniqueConstraint("source_url", name="uq_info_reasons_source_url"),
        UniqueConstraint("geo_id", "normalized_title", name="uq_info_reasons_geo_normalized_title"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    geo_id: Mapped[int] = mapped_column(ForeignKey("geos.id", ondelete="CASCADE"), index=True)
    source_id: Mapped[int | None] = mapped_column(ForeignKey("sources.id", ondelete="SET NULL"), nullable=True)
    title: Mapped[str] = mapped_column(String(500), nullable=False)
    normalized_title: Mapped[str] = mapped_column(String(500), nullable=False)
    source_url: Mapped[str] = mapped_column(String(1000), nullable=False)
    published_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    category: Mapped[InfoCategory] = mapped_column(Enum(InfoCategory), default=InfoCategory.other)
    short_description: Mapped[str] = mapped_column(Text, default="")
    emotional_trigger: Mapped[EmotionalTrigger] = mapped_column(Enum(EmotionalTrigger), default=EmotionalTrigger.other)
    relevance_period: Mapped[RelevancePeriod] = mapped_column(Enum(RelevancePeriod), default=RelevancePeriod.week)
    raw_content: Mapped[str] = mapped_column(Text, default="")
    reliability_score: Mapped[float] = mapped_column(Float, default=0.75)

    geo: Mapped["Geo"] = relationship()
    source: Mapped["Source | None"] = relationship(back_populates="info_reasons")
    angles: Mapped[list["Angle"]] = relationship(back_populates="info_reason", cascade="all, delete-orphan")
    risk_assessment: Mapped["RiskAssessment | None"] = relationship(back_populates="info_reason", cascade="all, delete-orphan")
