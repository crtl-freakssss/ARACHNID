from backend.models.schemas import RoverMode, RoverState
from backend.services.rover_state import RoverStateManager


def test_initial_state():
    state = RoverStateManager()
    status = state.get_status()

    assert status.connected is False
    assert status.state == RoverState.DISCONNECTED
    assert status.mode == RoverMode.MANUAL
    assert status.battery_percent == -1.0


def test_connection_transition():
    state = RoverStateManager()
    state.set_connected(True)
    status = state.get_status()

    assert status.connected is True
    assert status.state == RoverState.IDLE

    state.set_connected(False)
    assert state.get_status().state == RoverState.DISCONNECTED


def test_mode_change():
    state = RoverStateManager()
    state.set_connected(True)
    
    success = state.set_mode(RoverMode.AUTONOMOUS)
    assert success is True
    status = state.get_status()
    assert status.mode == RoverMode.AUTONOMOUS
    assert status.state == RoverState.AUTONOMOUS

    success = state.set_mode(RoverMode.MANUAL)
    assert success is True
    assert state.get_status().mode == RoverMode.MANUAL
    assert state.get_status().state == RoverState.MANUAL


def test_emergency_stop():
    state = RoverStateManager()
    state.set_connected(True)
    state.set_mode(RoverMode.AUTONOMOUS)
    state.emergency_stop()

    assert state.is_emergency_stopped() is True
    assert state.get_status().state == RoverState.EMERGENCY_STOP

    # Cannot switch mode during E-stop
    success = state.set_mode(RoverMode.MANUAL)
    assert success is False


def test_emergency_reset_does_not_resume():
    state = RoverStateManager()
    state.set_connected(True)
    state.set_mode(RoverMode.AUTONOMOUS)
    state.emergency_stop()
    state.reset_emergency_stop()

    status = state.get_status()
    assert status.state == RoverState.IDLE
    assert status.mode == RoverMode.MANUAL
    assert state.is_emergency_stopped() is False


def test_normal_stop():
    state = RoverStateManager()
    state.set_connected(True)
    state.set_mode(RoverMode.AUTONOMOUS)
    state.stop()

    assert state.get_status().state == RoverState.IDLE
