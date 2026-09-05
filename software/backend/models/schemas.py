from __future__ import annotations

import math
from enum import Enum
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator


class SensorStatus(str, Enum):
    OK = "OK"
    TIMEOUT = "TIMEOUT"
    OUT_OF_RANGE = "OUT_OF_RANGE"
    DISCONNECTED = "DISCONNECTED"
    INVALID = "INVALID"


class RoverMode(str, Enum):
    MANUAL = "MANUAL"
    AUTONOMOUS = "AUTONOMOUS"


class CommandSource(str, Enum):
    MANUAL = "MANUAL"
    AUTONOMY = "AUTONOMY"
    SYSTEM = "SYSTEM"


class RoverState(str, Enum):
    DISCONNECTED = "DISCONNECTED"
    CONNECTING = "CONNECTING"
    IDLE = "IDLE"
    MANUAL = "MANUAL"
    AUTONOMOUS = "AUTONOMOUS"
    NAVIGATING = "NAVIGATING"
    EXPLORING = "EXPLORING"
    EMERGENCY_STOP = "EMERGENCY_STOP"
    FAULT = "FAULT"


class HealthResponse(BaseModel):
    status: str = "ok"
    backend: bool = True
    hardware_connected: bool = True


class ToFScanData(BaseModel):
    angle_deg: float = 0.0
    distance_mm: float = -1.0
    valid: bool = False


class SensorStatusData(BaseModel):
    us_fc: SensorStatus = SensorStatus.OK
    us_fl: SensorStatus = SensorStatus.OK
    us_fr: SensorStatus = SensorStatus.OK
    us_l: SensorStatus = SensorStatus.OK
    us_r: SensorStatus = SensorStatus.OK
    tof_front: SensorStatus = SensorStatus.OK

    us_front: Optional[SensorStatus] = None
    us_45_left: Optional[SensorStatus] = None
    us_45_right: Optional[SensorStatus] = None
    us_left: Optional[SensorStatus] = None
    us_right: Optional[SensorStatus] = None


class Telemetry(BaseModel):
    timestamp_ms: int = 0
    seq: int = 0

    # Person A aliases
    us_fc_mm: float = -1.0
    us_fl_mm: float = -1.0
    us_fr_mm: float = -1.0
    us_l_mm: float = -1.0
    us_r_mm: float = -1.0

    # Physical hardware named channels
    us_front_mm: float = -1.0
    us_right_mm: float = -1.0
    us_left_mm: float = -1.0
    us_45_right_mm: float = -1.0
    us_45_left_mm: float = -1.0

    tof_front_mm: float = -1.0
    tof_angle_deg: Optional[float] = None
    tof_distance_mm: Optional[float] = None
    tof_scan: Optional[ToFScanData] = None

    sensor_status: SensorStatusData = Field(default_factory=SensorStatusData)



class RoverStatus(BaseModel):
    connected: bool = False
    state: RoverState = RoverState.DISCONNECTED
    mode: RoverMode = RoverMode.MANUAL
    battery_percent: float = Field(default=-1.0, ge=-1.0, le=100.0)
    pose: Optional[Pose2D] = None


class ModeRequest(BaseModel):
    mode: RoverMode


class ModeResponse(BaseModel):
    success: bool = True
    mode: RoverMode


class VelocityCommand(BaseModel):
    model_config = ConfigDict(extra="forbid")

    command_id: str = Field(..., min_length=1)
    timestamp_ms: int = Field(...)
    linear_mps: float = Field(...)
    angular_rads: float = Field(...)
    source: CommandSource = Field(default=CommandSource.MANUAL)

    @field_validator("linear_mps", "angular_rads")
    @classmethod
    def check_finite(cls, v: float) -> float:
        if not math.isfinite(v):
            raise ValueError("Velocity components must be finite numeric values")
        return v

    @field_validator("timestamp_ms")
    @classmethod
    def check_positive_timestamp(cls, v: int) -> int:
        if v < 0:
            raise ValueError("timestamp_ms cannot be negative")
        return v


# Alias CommandRequest to VelocityCommand for API compatibility
CommandRequest = VelocityCommand


class CommandResponse(BaseModel):
    success: bool = True
    command_id: str


class StopResponse(BaseModel):
    success: bool = True
    stopped: bool = True


class EmergencyStopResponse(BaseModel):
    success: bool = True
    emergency_stop: bool = True


class Point2D(BaseModel):
    x: float = 0.0
    y: float = 0.0


class Pose2D(BaseModel):
    x: float = 0.0
    y: float = 0.0
    theta: float = 0.0


class MapData(BaseModel):
    resolution_m_per_cell: float = 0.05
    width: int = 0
    height: int = 0
    origin: Point2D = Field(default_factory=Point2D)
    data: List[int] = Field(default_factory=list)


class NavigationData(BaseModel):
    status: str = "IDLE"
    goal: Optional[Point2D] = None
    path: List[Point2D] = Field(default_factory=list)


class ExplorationData(BaseModel):
    status: str = "IDLE"
    explored_percent: float = Field(default=0.0, ge=0.0, le=100.0)
    frontier_count: int = Field(default=0, ge=0)
    current_goal: Optional[Point2D] = None


class LogEntry(BaseModel):
    timestamp_ms: int
    level: str
    message: str


class LogsResponse(BaseModel):
    logs: List[LogEntry] = Field(default_factory=list)


class WebSocketMessage(BaseModel):
    type: str
    timestamp_ms: int
    data: Dict[str, Any] = Field(default_factory=dict)
