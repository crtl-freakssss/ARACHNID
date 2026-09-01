import pytest

from backend.models.schemas import CommandSource, VelocityCommand
from backend.safety.manager import SafetyManager
from backend.services.rover_state import RoverStateManager


def make_command(**overrides) -> VelocityCommand:
    data = {
        "command_id": "test-command-01",
        "timestamp_ms": 1000,
        "linear_mps": 0.2,
        "angular_rads": 0.0,
        "source": CommandSource.MANUAL,
    }
    data.update(overrides)
    return VelocityCommand(**data)


def test_valid_command():
    state = RoverStateManager()
    state.set_connected(True)
    safety = SafetyManager(state)

    # Should not raise
    safety.validate_velocity_command(make_command())
    assert safety.can_accept_command() is True


def test_emergency_stop_rejects_command():
    state = RoverStateManager()
    state.set_connected(True)
    state.emergency_stop()
    safety = SafetyManager(state)

    assert safety.can_accept_command() is False
    with pytest.raises(RuntimeError, match="EMERGENCY_STOP"):
        safety.validate_velocity_command(make_command())


def test_emergency_stop_rejects_mode_change():
    state = RoverStateManager()
    state.set_connected(True)
    state.emergency_stop()
    safety = SafetyManager(state)

    with pytest.raises(RuntimeError, match="Cannot change mode"):
        safety.validate_mode_change()


def test_nan_linear_velocity_rejected():
    with pytest.raises(ValueError):
        make_command(linear_mps=float("nan"))


def test_infinite_angular_velocity_rejected():
    with pytest.raises(ValueError):
        make_command(angular_rads=float("inf"))


def test_negative_timestamp_rejected():
    with pytest.raises(ValueError):
        make_command(timestamp_ms=-5)


def test_empty_command_id_rejected():
    with pytest.raises(ValueError):
        make_command(command_id="")
