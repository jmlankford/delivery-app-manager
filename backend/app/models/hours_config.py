from datetime import datetime, time, date, timezone
from sqlalchemy import SmallInteger, Boolean, Time, Date, Text, DateTime
from sqlalchemy.orm import Mapped, mapped_column
from app.database import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class HoursConfig(Base):
    """Weekly recurring hours. day_of_week: 0=Monday … 6=Sunday."""
    __tablename__ = "hours_config"

    day_of_week: Mapped[int] = mapped_column(SmallInteger, primary_key=True)  # 0–6
    open_time: Mapped[time] = mapped_column(Time, nullable=False)
    close_time: Mapped[time] = mapped_column(Time, nullable=False)
    is_closed: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)


class HoursOverride(Base):
    """Date-specific overrides (holidays, special closures)."""
    __tablename__ = "hours_overrides"

    override_date: Mapped[date] = mapped_column(Date, primary_key=True)
    is_closed: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    open_time: Mapped[time | None] = mapped_column(Time)
    close_time: Mapped[time | None] = mapped_column(Time)
    note: Mapped[str | None] = mapped_column(Text)


class MasterToggle(Base):
    """Singleton row — id is always True."""
    __tablename__ = "master_toggle"

    id: Mapped[bool] = mapped_column(Boolean, primary_key=True, default=True)
    all_platforms_open: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    changed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utcnow
    )
    changed_reason: Mapped[str | None] = mapped_column(Text)
