from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin


class Report(Base, TimestampMixin):
    __tablename__ = "reports"

    id: Mapped[int] = mapped_column(primary_key=True)
    geo_id: Mapped[int] = mapped_column(ForeignKey("geos.id", ondelete="CASCADE"), index=True)
    generated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    period_start: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    period_end: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    responsible_lead: Mapped[str] = mapped_column(default="Team Lead")
    previous_report_id: Mapped[int | None] = mapped_column(ForeignKey("reports.id"), nullable=True)
    markdown_content: Mapped[str] = mapped_column(Text, nullable=False)

    geo: Mapped["Geo"] = relationship(back_populates="reports")
    feedback: Mapped[list["Feedback"]] = relationship(back_populates="report", cascade="all, delete-orphan")
