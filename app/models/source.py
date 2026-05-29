from sqlalchemy import Boolean, Enum, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin
from app.models.enums import SourceType


class Source(Base, TimestampMixin):
    __tablename__ = "sources"

    id: Mapped[int] = mapped_column(primary_key=True)
    geo_id: Mapped[int] = mapped_column(ForeignKey("geos.id", ondelete="CASCADE"), index=True)
    name: Mapped[str] = mapped_column(String(180), nullable=False)
    url: Mapped[str] = mapped_column(String(1000), nullable=False)
    source_type: Mapped[SourceType] = mapped_column(Enum(SourceType), default=SourceType.rss)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    geo: Mapped["Geo"] = relationship(back_populates="sources")
    info_reasons: Mapped[list["InfoReason"]] = relationship(back_populates="source")
