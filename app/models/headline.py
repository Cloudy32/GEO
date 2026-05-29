from sqlalchemy import Enum, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin
from app.models.enums import HeadlineFormat


class Headline(Base, TimestampMixin):
    __tablename__ = "headlines"

    id: Mapped[int] = mapped_column(primary_key=True)
    angle_id: Mapped[int] = mapped_column(ForeignKey("angles.id", ondelete="CASCADE"), index=True)
    text: Mapped[str] = mapped_column(String(500), nullable=False)
    format: Mapped[HeadlineFormat] = mapped_column(Enum(HeadlineFormat), default=HeadlineFormat.intrigue)
    length_chars: Mapped[int] = mapped_column(nullable=False)

    angle: Mapped["Angle"] = relationship(back_populates="headlines")
