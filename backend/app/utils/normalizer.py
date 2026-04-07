"""
Cross-platform order normalization.

All webhook handlers convert their platform-specific payload into a
NormalizedOrder before persisting or broadcasting. This is the single
most business-critical utility in the codebase — every platform's order
data passes through here.
"""
from dataclasses import dataclass, field
from typing import Any


@dataclass
class NormalizedOrder:
    platform: str
    platform_order_id: str
    status: str
    customer_name: str | None
    items: list[dict[str, Any]]
    subtotal_cents: int
    total_cents: int
    error_reason: str | None
    raw_payload: dict[str, Any]


# ---------------------------------------------------------------------------
# Square
# ---------------------------------------------------------------------------

_SQUARE_STATUS_MAP = {
    "OPEN": "pending",
    "COMPLETED": "completed",
    "CANCELED": "cancelled",
}


def normalize_square_order(order: dict[str, Any], raw_payload: dict[str, Any]) -> NormalizedOrder:
    status_raw = order.get("state", "OPEN")
    status = _SQUARE_STATUS_MAP.get(status_raw, "pending")

    fulfillments = order.get("fulfillments", [])
    customer_name: str | None = None
    if fulfillments:
        recipient = fulfillments[0].get("delivery_details", {}).get("recipient") or \
                    fulfillments[0].get("pickup_details", {}).get("recipient", {})
        customer_name = recipient.get("display_name")

    line_items = order.get("line_items", [])
    items = [
        {
            "name": li.get("name"),
            "quantity": li.get("quantity"),
            "base_price_cents": int(li.get("base_price_money", {}).get("amount", 0)),
        }
        for li in line_items
    ]

    money = order.get("total_money", {})
    total_cents = int(money.get("amount", 0))
    net_amounts = order.get("net_amounts", {})
    subtotal_cents = int(net_amounts.get("total_money", {}).get("amount", total_cents))

    # Detect errors: if any tenders failed
    error_reason: str | None = None
    tenders = order.get("tenders", [])
    for tender in tenders:
        if tender.get("card_details", {}).get("status") in ("FAILED", "VOIDED"):
            error_reason = f"Payment {tender.get('card_details', {}).get('status', 'FAILED').lower()}"
            status = "error"
            break

    return NormalizedOrder(
        platform="square",
        platform_order_id=order.get("id", ""),
        status=status,
        customer_name=customer_name,
        items=items,
        subtotal_cents=subtotal_cents,
        total_cents=total_cents,
        error_reason=error_reason,
        raw_payload=raw_payload,
    )


# ---------------------------------------------------------------------------
# DoorDash — Phase 3
# ---------------------------------------------------------------------------

def normalize_doordash_order(payload: dict[str, Any]) -> NormalizedOrder:
    """Stub — Phase 3 implements full field mapping."""
    return NormalizedOrder(
        platform="doordash",
        platform_order_id=str(payload.get("external_delivery_id", "")),
        status="pending",
        customer_name=None,
        items=[],
        subtotal_cents=0,
        total_cents=0,
        error_reason=None,
        raw_payload=payload,
    )


# ---------------------------------------------------------------------------
# Grubhub — Phase 3
# ---------------------------------------------------------------------------

def normalize_grubhub_order(payload: dict[str, Any]) -> NormalizedOrder:
    """Stub — Phase 3 implements full field mapping."""
    return NormalizedOrder(
        platform="grubhub",
        platform_order_id=str(payload.get("id", "")),
        status="pending",
        customer_name=None,
        items=[],
        subtotal_cents=0,
        total_cents=0,
        error_reason=None,
        raw_payload=payload,
    )


# ---------------------------------------------------------------------------
# Uber Eats — Phase 3
# ---------------------------------------------------------------------------

def normalize_ubereats_order(payload: dict[str, Any]) -> NormalizedOrder:
    """Stub — Phase 3 implements full field mapping."""
    return NormalizedOrder(
        platform="ubereats",
        platform_order_id=str(payload.get("id", "")),
        status="pending",
        customer_name=None,
        items=[],
        subtotal_cents=0,
        total_cents=0,
        error_reason=None,
        raw_payload=payload,
    )
