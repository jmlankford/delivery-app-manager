import uuid
from datetime import datetime, timezone
from sqlalchemy import String, Boolean, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class EightySixSchedule(Base):
    __tablename__ = "eighty_six_schedules"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    item_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("catalog_items.id", ondelete="CASCADE"), nullable=False
    )
    mode: Mapped[str] = mapped_column(String(20), nullable=False)  # datetime | next_open
    restore_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    is_restored: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utcnow
    )
    restored_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    item: Mapped["CatalogItem"] = relationship(back_populates="eighty_six_schedules")  # type: ignore[name-defined]


# Avoid circular import
from app.models.catalog import CatalogItem  # noqa: E402, F401
