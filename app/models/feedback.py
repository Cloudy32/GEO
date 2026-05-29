from sqlalchemy import Enum, Float, ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin
from app.models.enums import FeedbackStatus


class Feedback(Base, TimestampMixin):
    __tablename__ = "feedback"

    id: Mapped[int] = mapped_column(primary_key=True)
    report_id: Mapped[int] = mapped_column(ForeignKey("reports.id", ondelete="CASCADE"), index=True)
    angle_id: Mapped[int] = mapped_column(ForeignKey("angles.id", ondelete="CASCADE"), index=True)
    status: Mapped[FeedbackStatus] = mapped_column(Enum(FeedbackStatus), default=FeedbackStatus.pending)
    comment: Mapped[str] = mapped_column(Text, default="")
    result_metric: Mapped[float | None] = mapped_column(Float, nullable=True)

    report: Mapped["Report"] = relationship(back_populates="feedback")
    angle: Mapped["Angle"] = relationship(back_populates="feedback")
