"""
WebSocket ConnectionManager with Redis pub/sub fan-out.

Flow:
  Any backend worker publishes to Redis channel "events:live"
  → This manager's subscriber loop receives it
  → Broadcasts JSON to all connected browser WebSocket clients

This decouples webhook workers from WebSocket connections so Uvicorn
multi-worker deployments work correctly — every connected browser receives
every event regardless of which worker received the webhook.
"""
import asyncio
import json
import logging
from typing import Any

import redis.asyncio as aioredis
from fastapi import WebSocket

from app.config import get_settings

logger = logging.getLogger(__name__)

REDIS_CHANNEL = "events:live"


class ConnectionManager:
    def __init__(self) -> None:
        self._connections: list[WebSocket] = []
        self._redis: aioredis.Redis | None = None
        self._subscriber_task: asyncio.Task | None = None

    async def startup(self) -> None:
        settings = get_settings()
        self._redis = aioredis.from_url(settings.redis_url, decode_responses=True)
        self._subscriber_task = asyncio.create_task(self._subscribe_loop())
        logger.info("WebSocket ConnectionManager started")

    async def shutdown(self) -> None:
        if self._subscriber_task:
            self._subscriber_task.cancel()
        if self._redis:
            await self._redis.aclose()
        logger.info("WebSocket ConnectionManager shut down")

    async def connect(self, websocket: WebSocket) -> None:
        await websocket.accept()
        self._connections.append(websocket)
        logger.info("WebSocket client connected; total=%d", len(self._connections))

    def disconnect(self, websocket: WebSocket) -> None:
        self._connections = [c for c in self._connections if c is not websocket]
        logger.info("WebSocket client disconnected; total=%d", len(self._connections))

    async def publish(self, event_type: str, data: dict[str, Any]) -> None:
        """Publish an event to the Redis channel so all workers broadcast it."""
        if self._redis is None:
            return
        payload = json.dumps({"type": event_type, "data": data})
        await self._redis.publish(REDIS_CHANNEL, payload)

    async def _broadcast(self, message: str) -> None:
        dead: list[WebSocket] = []
        for ws in list(self._connections):
            try:
                await ws.send_text(message)
            except Exception:
                dead.append(ws)
        for ws in dead:
            self.disconnect(ws)

    async def _subscribe_loop(self) -> None:
        settings = get_settings()
        while True:
            try:
                redis = aioredis.from_url(settings.redis_url, decode_responses=True)
                pubsub = redis.pubsub()
                await pubsub.subscribe(REDIS_CHANNEL)
                logger.info("Subscribed to Redis channel: %s", REDIS_CHANNEL)
                async for message in pubsub.listen():
                    if message["type"] == "message":
                        await self._broadcast(message["data"])
            except asyncio.CancelledError:
                return
            except Exception as exc:
                logger.warning("Redis subscriber error, reconnecting in 5s: %s", exc)
                await asyncio.sleep(5)


manager = ConnectionManager()
