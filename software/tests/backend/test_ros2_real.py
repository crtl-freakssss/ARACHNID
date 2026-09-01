import asyncio
import pytest
from backend.models.schemas import RoverState
from backend.ros2.real_provider import RealROS2Provider
from backend.services.rover_state import RoverStateManager
from backend.websocket.manager import WebSocketManager


def test_real_ros2_provider_lifecycle():
    async def _run():
        rover_state = RoverStateManager()
        ws_manager = WebSocketManager()
        provider = RealROS2Provider(rover_state=rover_state, websocket_manager=ws_manager)

        assert not provider.is_connected()

        await provider.start()
        assert provider.is_connected()
        assert rover_state.get_status().connected

        telemetry = provider.get_telemetry()
        assert telemetry.us_fl_mm == 1200.0
        assert telemetry.tof_front_mm == 880.0

        map_data = provider.get_map()
        assert map_data.resolution_m_per_cell == 0.05

        nav_data = provider.get_navigation()
        assert nav_data.status == "IDLE"

        exp_data = provider.get_exploration()
        assert exp_data.status == "IDLE"

        # Send velocity command
        res = await provider.send_command({"command_id": "test-cmd", "linear_mps": 0.2, "angular_rads": 0.0})
        assert res["success"]

        # Normal stop
        await provider.stop_rover()
        assert rover_state.get_status().state == RoverState.IDLE

        # Emergency stop
        await provider.emergency_stop()
        assert rover_state.get_status().state == RoverState.EMERGENCY_STOP

        # Reset emergency stop
        await provider.reset_emergency_stop()
        assert rover_state.get_status().state == RoverState.IDLE

        await provider.stop()
        assert not provider.is_connected()

    asyncio.run(_run())
