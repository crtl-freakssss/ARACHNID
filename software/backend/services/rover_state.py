from __future__ import annotations

from threading import RLock
from typing import Optional

from backend.models.schemas import (
    RoverMode,
    RoverState,
    RoverStatus,
    Telemetry,
)


class RoverStateManager:
    """
    Authoritative state manager for ARACHNID Rover.
    Thread-safe implementation with RLock.
    """

    def __init__(self) -> None:
        self._lock = RLock()
        self._connected = False
        self._state = RoverState.DISCONNECTED
        self._mode = RoverMode.MANUAL
        self._battery_percent = -1.0
        self._telemetry: Optional[Telemetry] = None

    def set_connected(self, connected: bool) -> None:
        with self._lock:
            self._connected = connected
            if not connected:
                self._state = RoverState.DISCONNECTED
            elif self._state == RoverState.DISCONNECTED:
                self._state = RoverState.IDLE

    def set_mode(self, mode: RoverMode | str) -> bool:
        if isinstance(mode, str):
            mode = RoverMode(mode)

        with self._lock:
            if self._state == RoverState.EMERGENCY_STOP:
                return False

            self._mode = mode
            if self._connected:
                if mode == RoverMode.MANUAL:
                    self._state = RoverState.MANUAL
                else:
                    self._state = RoverState.AUTONOMOUS
            return True

    def get_mode(self) -> RoverMode:
        with self._lock:
            return self._mode

    def set_state(self, state: RoverState | str) -> None:
        if isinstance(state, str):
            state = RoverState(state)

        with self._lock:
            self._state = state

    def get_state(self) -> RoverState:
        with self._lock:
            return self._state

    def set_battery(self, battery_percent: float) -> None:
        with self._lock:
            self._battery_percent = battery_percent

    def set_telemetry(self, telemetry: Telemetry) -> None:
        with self._lock:
            self._telemetry = telemetry

    def get_status(self) -> RoverStatus:
        with self._lock:
            return RoverStatus(
                connected=self._connected,
                state=self._state,
                mode=self._mode,
                battery_percent=self._battery_percent,
            )

    def get_telemetry(self) -> Optional[Telemetry]:
        with self._lock:
            return self._telemetry

    def emergency_stop(self) -> None:
        with self._lock:
            self._state = RoverState.EMERGENCY_STOP

    def reset_emergency_stop(self) -> None:
        with self._lock:
            # Never automatically resume movement
            if self._connected:
                self._state = RoverState.IDLE
            else:
                self._state = RoverState.DISCONNECTED
            self._mode = RoverMode.MANUAL

    def stop(self) -> None:
        with self._lock:
            if self._state != RoverState.EMERGENCY_STOP:
                if self._connected:
                    self._state = RoverState.IDLE
                else:
                    self._state = RoverState.DISCONNECTED

    def is_emergency_stopped(self) -> bool:
        with self._lock:
            return self._state == RoverState.EMERGENCY_STOP
