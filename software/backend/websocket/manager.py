from __future__ import annotations

import asyncio
from typing import Any, Dict, Set

from fastapi import WebSocket


ALLOWED_EVENTS = {
    "rover_status",
    "sensor_telemetry",
    "map_update",
    "navigation_update",
    "exploration_update",
    "battery_update",
    "log_event",
    "safety_event",
}


class WebSocketManager:
    """
    WebSocket connection and broadcast manager for ARACHNID.
    Supports multiple connected clients, event validation, and safe disconnection.
    """

    def __init__(self) -> None:
        self._connections: Set[WebSocket] = set()
        self._lock = asyncio.Lock()

    async def connect(self, websocket: WebSocket) -> None:
        await websocket.accept()
        async with self._lock:
            self._connections.add(websocket)

    async def disconnect(self, websocket: WebSocket) -> None:
        async with self._lock:
            self._connections.discard(websocket)

    async def broadcast(
        self,
        event_type: str,
        timestamp_ms: int,
        data: Dict[str, Any],
    ) -> None:
        if event_type not in ALLOWED_EVENTS:
            raise ValueError(f"Unsupported WebSocket event: {event_type}")

        message = {
            "type": event_type,
            "timestamp_ms": timestamp_ms,
            "data": data,
        }

        async with self._lock:
            connections = list(self._connections)

        dead_connections = []
        for ws in connections:
            try:
                await ws.send_json(message)
            except Exception:
                dead_connections.append(ws)

        if dead_connections:
            async with self._lock:
                for ws in dead_connections:
                    self._connections.discard(ws)

    async def count(self) -> int:
        async with self._lock:
            return len(self._connections)
