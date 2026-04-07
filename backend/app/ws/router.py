from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from app.ws.manager import manager

router = APIRouter()


@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket) -> None:
    await manager.connect(websocket)
    try:
        while True:
            # Keep connection alive; client-side ping/pong handled by the browser
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)
