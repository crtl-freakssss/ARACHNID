from __future__ import annotations

import asyncio
import time
from typing import Any, Dict, Optional

from backend.models.schemas import (
    ExplorationData,
    MapData,
    NavigationData,
    Point2D,
    SensorStatus,
    SensorStatusData,
    Telemetry,
)
from backend.ros2.base import ROS2ProviderBase
from backend.services.rover_state import RoverStateManager
from backend.websocket.manager import WebSocketManager


class MockROS2Provider(ROS2ProviderBase):
    """
    Mock ROS2 provider for development and testing.

    Provides simulated telemetry, map, navigation, and exploration data
    to decouple backend/frontend development from ROS2 hardware.
    """

    def __init__(
        self,
        rover_state: RoverStateManager,
        websocket_manager: WebSocketManager,
    ) -> None:
        self.rover_state = rover_state
        self.websocket_manager = websocket_manager

        self._running = False
        self._task: Optional[asyncio.Task] = None
        self._seq = 0

        self._navigation = NavigationData(
            status="IDLE",
            goal=Point2D(x=0.0, y=0.0),
            path=[],
        )

        self._exploration = ExplorationData(
            status="IDLE",
            explored_percent=0.0,
            frontier_count=0,
            current_goal=Point2D(x=0.0, y=0.0),
        )

        self._map = MapData(
            resolution_m_per_cell=0.05,
            width=20,
            height=20,
            origin=Point2D(x=0.0, y=0.0),
            data=[0] * (20 * 20),
        )

        # Initial baseline telemetry
        self._current_telemetry = Telemetry(
            timestamp_ms=int(time.time() * 1000),
            seq=0,
            us_fl_mm=1200.0,
            us_fr_mm=950.0,
            us_l_mm=760.0,
            us_r_mm=1430.0,
            tof_front_mm=880.0,
            sensor_status=SensorStatusData(
                us_fl=SensorStatus.OK,
                us_fr=SensorStatus.OK,
                us_l=SensorStatus.OK,
                us_r=SensorStatus.OK,
                tof_front=SensorStatus.OK,
            ),
        )
        self.rover_state.set_telemetry(self._current_telemetry)
        self.rover_state.set_battery(78.0)

    def is_connected(self) -> bool:
        return self._running

    async def start(self) -> None:
        if self._running:
            return

        self._running = True
        self.rover_state.set_connected(True)
        self._task = asyncio.create_task(self._telemetry_loop())

    async def stop(self) -> None:
        self._running = False
        if self._task is not None:
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass
            self._task = None

        self.rover_state.set_connected(False)

    async def _telemetry_loop(self) -> None:
        while self._running:
            try:
                self._seq += 1
                timestamp_ms = int(time.time() * 1000)

                telemetry = Telemetry(
                    timestamp_ms=timestamp_ms,
                    seq=self._seq,
                    us_fl_mm=1200.0,
                    us_fr_mm=950.0,
                    us_l_mm=760.0,
                    us_r_mm=1430.0,
                    tof_front_mm=880.0,
                    sensor_status=SensorStatusData(
                        us_fl=SensorStatus.OK,
                        us_fr=SensorStatus.OK,
                        us_l=SensorStatus.OK,
                        us_r=SensorStatus.OK,
                        tof_front=SensorStatus.OK,
                    ),
                )
                self._current_telemetry = telemetry

                self.rover_state.set_telemetry(telemetry)
                self.rover_state.set_battery(78.0)

                await self.websocket_manager.broadcast(
                    "sensor_telemetry",
                    timestamp_ms,
                    telemetry.model_dump(),
                )

                await self.websocket_manager.broadcast(
                    "rover_status",
                    timestamp_ms,
                    self.rover_state.get_status().model_dump(),
                )

                await self.websocket_manager.broadcast(
                    "battery_update",
                    timestamp_ms,
                    {"battery_percent": 78.0},
                )

                await asyncio.sleep(0.5)
            except asyncio.CancelledError:
                break
            except Exception:
                await asyncio.sleep(0.5)

    def get_telemetry(self) -> Telemetry:
        telemetry = self.rover_state.get_telemetry()
        if telemetry is None:
            return self._current_telemetry
        return telemetry

    def get_map(self) -> MapData:
        return self._map

    def get_navigation(self) -> NavigationData:
        return self._navigation

    def get_exploration(self) -> ExplorationData:
        return self._exploration

    async def send_command(self, command: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "success": True,
            "command_id": command.get("command_id", "unknown"),
        }

    async def send_velocity_command(
        self,
        linear_mps: float,
        angular_rads: float,
    ) -> None:
        _ = linear_mps
        _ = angular_rads

    async def stop_rover(self) -> None:
        self.rover_state.stop()

    async def emergency_stop(self) -> None:
        self.rover_state.emergency_stop()

    async def reset_emergency_stop(self) -> None:
        self.rover_state.reset_emergency_stop()
