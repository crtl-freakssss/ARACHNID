from __future__ import annotations

import os
from typing import Optional

from backend.ros2.base import ROS2ProviderBase
from backend.ros2.mock_provider import MockROS2Provider
from backend.ros2.real_provider import RealROS2Provider
from backend.ros2.simulator.simulated_provider import SimulatedROS2Provider
from backend.services.rover_state import RoverStateManager
from backend.websocket.manager import WebSocketManager


def get_ros2_provider(
    rover_state: RoverStateManager,
    websocket_manager: WebSocketManager,
    provider_type: Optional[str] = None,
) -> ROS2ProviderBase:
    """
    Factory creating either RealROS2Provider, SimulatedROS2Provider, or MockROS2Provider.

    Selection priority:
    1. Explicit provider_type argument ('real', 'simulated', 'mock')
    2. Environment variable ARACHNID_ROS2_PROVIDER
    3. Default to MockROS2Provider for local testing
    """
    selected = (provider_type or os.environ.get("ARACHNID_ROS2_PROVIDER", "mock")).lower()

    if selected == "real":
        return RealROS2Provider(
            rover_state=rover_state,
            websocket_manager=websocket_manager,
        )
    elif selected == "simulated":
        return SimulatedROS2Provider(
            rover_state=rover_state,
            websocket_manager=websocket_manager,
        )

    return MockROS2Provider(
        rover_state=rover_state,
        websocket_manager=websocket_manager,
    )
