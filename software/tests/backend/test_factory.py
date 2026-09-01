import os
import pytest
from backend.ros2.factory import get_ros2_provider
from backend.ros2.mock_provider import MockROS2Provider
from backend.ros2.real_provider import RealROS2Provider
from backend.services.rover_state import RoverStateManager
from backend.websocket.manager import WebSocketManager


def test_factory_default_mock():
    rover_state = RoverStateManager()
    ws_manager = WebSocketManager()
    provider = get_ros2_provider(rover_state, ws_manager)
    assert isinstance(provider, MockROS2Provider)


def test_factory_explicit_real():
    rover_state = RoverStateManager()
    ws_manager = WebSocketManager()
    provider = get_ros2_provider(rover_state, ws_manager, provider_type="real")
    assert isinstance(provider, RealROS2Provider)


def test_factory_env_override(monkeypatch):
    monkeypatch.setenv("ARACHNID_ROS2_PROVIDER", "real")
    rover_state = RoverStateManager()
    ws_manager = WebSocketManager()
    provider = get_ros2_provider(rover_state, ws_manager)
    assert isinstance(provider, RealROS2Provider)
