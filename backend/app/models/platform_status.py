from datetime import datetime, timezone
from sqlalchemy import String, Boolean, Text, DateTime
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column
from app.database import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class PlatformStatus(Base):
    __tablename__ = "platform_status"

    platform: Mapped[str] = mapped_column(String(20), primary_key=True)  # square | doordash | grubhub | ubereats
    is_online: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    accepting_orders: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    last_checked_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utcnow
    )
    last_error: Mapped[str | None] = mapped_column(Text)
    raw_status_data: Mapped[dict | None] = mapped_column(JSONB)
