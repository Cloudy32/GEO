from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin


class RiskAssessment(Base, TimestampMixin):
    __tablename__ = "risk_assessments"

    id: Mapped[int] = mapped_column(primary_key=True)
    info_reason_id: Mapped[int] = mapped_column(ForeignKey("info_reasons.id", ondelete="CASCADE"), unique=True)
    legal_risk: Mapped[str] = mapped_column(String(50), default="low")
    platform_ban_risk: Mapped[str] = mapped_column(String(50), default="low")
    audience_negative_risk: Mapped[str] = mapped_column(String(50), default="medium")
    reputation_risk: Mapped[str] = mapped_column(String(50), default="low")
    expiration_risk: Mapped[str] = mapped_column(String(50), default="medium")
    risk_summary: Mapped[str] = mapped_column(Text, default="")

    info_reason: Mapped["InfoReason"] = relationship(back_populates="risk_assessment")
