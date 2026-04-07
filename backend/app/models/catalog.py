import uuid
from datetime import datetime, timezone
from sqlalchemy import String, Integer, Boolean, BigInteger, Text, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class CatalogItem(Base):
    __tablename__ = "catalog_items"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    square_item_id: Mapped[str] = mapped_column(String(128), unique=True, nullable=False)
    square_version: Mapped[int] = mapped_column(BigInteger, nullable=False, default=0)
    name: Mapped[str] = mapped_column(String(256), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    category: Mapped[str | None] = mapped_column(String(128))
    is_deleted: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    available_for_delivery: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    image_url: Mapped[str | None] = mapped_column(Text)
    raw_square_data: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict)
    synced_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utcnow
    )

    variations: Mapped[list["CatalogVariation"]] = relationship(
        back_populates="item", cascade="all, delete-orphan"
    )
    modifier_groups: Mapped[list["ModifierGroup"]] = relationship(
        back_populates="item", cascade="all, delete-orphan"
    )
    eighty_six_schedules: Mapped[list["EightySixSchedule"]] = relationship(  # type: ignore[name-defined]
        back_populates="item", cascade="all, delete-orphan"
    )


class CatalogVariation(Base):
    __tablename__ = "catalog_variations"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    item_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("catalog_items.id", ondelete="CASCADE"), nullable=False
    )
    square_var_id: Mapped[str] = mapped_column(String(128), unique=True, nullable=False)
    name: Mapped[str | None] = mapped_column(String(128))
    price_cents: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    is_deleted: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)

    item: Mapped["CatalogItem"] = relationship(back_populates="variations")


class ModifierGroup(Base):
    __tablename__ = "modifier_groups"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    square_group_id: Mapped[str] = mapped_column(String(128), unique=True, nullable=False)
    item_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("catalog_items.id", ondelete="CASCADE")
    )
    name: Mapped[str] = mapped_column(String(128), nullable=False)
    selection_type: Mapped[str] = mapped_column(String(20), nullable=False, default="MULTIPLE")

    item: Mapped["CatalogItem | None"] = relationship(back_populates="modifier_groups")
    options: Mapped[list["ModifierOption"]] = relationship(
        back_populates="group", cascade="all, delete-orphan"
    )


class ModifierOption(Base):
    __tablename__ = "modifier_options"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    group_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("modifier_groups.id", ondelete="CASCADE"), nullable=False
    )
    square_mod_id: Mapped[str] = mapped_column(String(128), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(128), nullable=False)
    price_cents: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    group: Mapped["ModifierGroup"] = relationship(back_populates="options")


# Avoid circular import — import here after class definition
from app.models.eighty_six import EightySixSchedule  # noqa: E402, F401
CatalogItem.eighty_six_schedules  # reference to trigger attribute resolution
