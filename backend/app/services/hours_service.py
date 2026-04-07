"""
Hours management service.

Phase 4 wires sync_hours_to_all() to real platform clients.
Phase 0/1: stores hours in DB only.
"""
import logging
from typing import Any
from sqlalchemy.ext.asyncio import AsyncSession

logger = logging.getLogger(__name__)

PLATFORMS = ("square", "doordash", "grubhub", "ubereats")


async def sync_hours_to_all(hours_data: list[dict[str, Any]]) -> dict[str, str]:
    """
    Push hours to all 4 platforms. Returns per-platform result.
    Phase 4: replace stubs with real integration calls.
    """
    results: dict[str, str] = {}
    for platform in PLATFORMS:
        try:
            await _sync_to_platform(platform, hours_data)
            results[platform] = "ok"
        except Exception as exc:
            logger.error("Failed to sync hours to %s: %s", platform, exc)
            results[platform] = f"error: {exc}"
    return results


async def _sync_to_platform(platform: str, hours_data: list[dict[str, Any]]) -> None:
    """Stub — Phase 4 implements real API calls per platform."""
    logger.info("Hours sync to %s (stub — Phase 4)", platform)


async def set_master_toggle(open_state: bool) -> dict[str, str]:
    """
    Pause/resume all platforms simultaneously.
    Phase 4: replace stubs with real API calls.
    """
    results: dict[str, str] = {}
    for platform in PLATFORMS:
        try:
            logger.info("Master toggle %s → %s (stub — Phase 4)", platform, "open" if open_state else "closed")
            results[platform] = "ok"
        except Exception as exc:
            logger.error("Failed to toggle %s: %s", platform, exc)
            results[platform] = f"error: {exc}"
    return results
