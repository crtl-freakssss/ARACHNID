from __future__ import annotations

from contextlib import asynccontextmanager
from typing import AsyncIterator

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

from backend.api.routes import create_router
from backend.logging.logger import RoverLogger
from backend.ros2 import get_ros2_provider
from backend.safety.manager import SafetyManager
from backend.services.rover_state import RoverStateManager
from backend.websocket.manager import WebSocketManager

# ─────────────────────────────────────────────────────────────
# Shared Service Singletons
# ─────────────────────────────────────────────────────────────
rover_state = RoverStateManager()
websocket_manager = WebSocketManager()
logger = RoverLogger()

safety_manager = SafetyManager(
    rover_state=rover_state,
)

ros2_provider = get_ros2_provider(
    rover_state=rover_state,
    websocket_manager=websocket_manager,
)
mock_ros2 = ros2_provider


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    logger.info("ARACHNID backend starting up")
    await ros2_provider.start()
    logger.info(f"ROS2 provider ({ros2_provider.__class__.__name__}) started")

    yield

    logger.info("ARACHNID backend shutting down")
    await ros2_provider.stop()
    logger.info("ROS2 provider stopped cleanly")


app = FastAPI(
    title="ARACHNID Rover Backend",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(
    create_router(
        rover_state=rover_state,
        safety_manager=safety_manager,
        logger=logger,
        ros2_provider=ros2_provider,
    )
)


@app.websocket("/ws")
@app.websocket("/ws/robot")
async def websocket_endpoint(websocket: WebSocket) -> None:
    await websocket_manager.connect(websocket)
    logger.info("WebSocket client connected")

    try:
        while True:
            try:
                # Wait for any incoming client message (keepalive/ping/requests)
                await websocket.receive_text()
            except (WebSocketDisconnect, RuntimeError):
                break
    finally:
        await websocket_manager.disconnect(websocket)
        logger.info("WebSocket client disconnected")