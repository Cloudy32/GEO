from sqlalchemy import Enum, ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin
from app.models.enums import CreativeType, TestingPriority


class Angle(Base, TimestampMixin):
    __tablename__ = "angles"

    id: Mapped[int] = mapped_column(primary_key=True)
    info_reason_id: Mapped[int] = mapped_column(ForeignKey("info_reasons.id", ondelete="CASCADE"), index=True)
    angle_text: Mapped[str] = mapped_column(Text, nullable=False)
    offer_connection: Mapped[str] = mapped_column(Text, nullable=False)
    audience_pain: Mapped[str] = mapped_column(Text, nullable=False)
    creative_type: Mapped[CreativeType] = mapped_column(Enum(CreativeType), default=CreativeType.news)
    testing_priority: Mapped[TestingPriority] = mapped_column(Enum(TestingPriority), default=TestingPriority.B)

    info_reason: Mapped["InfoReason"] = relationship(back_populates="angles")
    headlines: Mapped[list["Headline"]] = relationship(back_populates="angle", cascade="all, delete-orphan")
    feedback: Mapped[list["Feedback"]] = relationship(back_populates="angle")
