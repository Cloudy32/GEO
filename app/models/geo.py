from sqlalchemy import Boolean, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin


class Geo(Base, TimestampMixin):
    __tablename__ = "geos"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    country_code: Mapped[str] = mapped_column(String(8), nullable=False, index=True)
    language: Mapped[str] = mapped_column(String(16), nullable=False, default="ru")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    sources: Mapped[list["Source"]] = relationship(back_populates="geo", cascade="all, delete-orphan")
    reports: Mapped[list["Report"]] = relationship(back_populates="geo")
