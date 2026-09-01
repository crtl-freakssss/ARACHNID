from __future__ import annotations

import time
from typing import Any, Dict, List, Optional

from backend.models.schemas import (
    ExplorationData,
    MapData,
    NavigationData,
    Point2D,
    SensorStatus,
    SensorStatusData,
    Telemetry,
)

# Hardware Range Limits (mm)
MAX_ULTRASONIC_RANGE_MM = 4000.0
MIN_ULTRASONIC_RANGE_MM = 20.0
MAX_TOF_RANGE_MM = 2000.0
MIN_TOF_RANGE_MM = 10.0


class SensorAdapter:
    """
    Adapter and validator for ARACHNID 4x Ultrasonic + 1x ToF distance sensors.
    """

    @staticmethod
    def validate_sensor_reading(
        val_mm: Optional[float],
        min_range_mm: float,
        max_range_mm: float,
    ) -> tuple[float, SensorStatus]:
        if val_mm is None or val_mm < 0:
            return -1.0, SensorStatus.DISCONNECTED

        if val_mm < min_range_mm or val_mm > max_range_mm:
            return float(val_mm), SensorStatus.OUT_OF_RANGE

        return float(val_mm), SensorStatus.OK

    @classmethod
    def convert_raw_telemetry(
        cls,
        raw: Dict[str, Any],
        seq: int,
    ) -> Telemetry:
        now_ms = int(time.time() * 1000)

        # 1. Ultrasonic Front-Left
        us_fl_raw = raw.get("us_fl_mm", raw.get("us_fl", -1.0))
        us_fl_mm, us_fl_status = cls.validate_sensor_reading(
            us_fl_raw, MIN_ULTRASONIC_RANGE_MM, MAX_ULTRASONIC_RANGE_MM
        )

        # 2. Ultrasonic Front-Right
        us_fr_raw = raw.get("us_fr_mm", raw.get("us_fr", -1.0))
        us_fr_mm, us_fr_status = cls.validate_sensor_reading(
            us_fr_raw, MIN_ULTRASONIC_RANGE_MM, MAX_ULTRASONIC_RANGE_MM
        )

        # 3. Ultrasonic Left
        us_l_raw = raw.get("us_l_mm", raw.get("us_l", -1.0))
        us_l_mm, us_l_status = cls.validate_sensor_reading(
            us_l_raw, MIN_ULTRASONIC_RANGE_MM, MAX_ULTRASONIC_RANGE_MM
        )

        # 4. Ultrasonic Right
        us_r_raw = raw.get("us_r_mm", raw.get("us_r", -1.0))
        us_r_mm, us_r_status = cls.validate_sensor_reading(
            us_r_raw, MIN_ULTRASONIC_RANGE_MM, MAX_ULTRASONIC_RANGE_MM
        )

        # 5. Time-of-Flight Front
        tof_raw = raw.get("tof_front_mm", raw.get("tof_front", raw.get("tof", -1.0)))
        tof_mm, tof_status = cls.validate_sensor_reading(
            tof_raw, MIN_TOF_RANGE_MM, MAX_TOF_RANGE_MM
        )

        return Telemetry(
            timestamp_ms=raw.get("timestamp_ms", now_ms),
            seq=seq,
            us_fl_mm=us_fl_mm,
            us_fr_mm=us_fr_mm,
            us_l_mm=us_l_mm,
            us_r_mm=us_r_mm,
            tof_front_mm=tof_mm,
            sensor_status=SensorStatusData(
                us_fl=us_fl_status,
                us_fr=us_fr_status,
                us_l=us_l_status,
                us_r=us_r_status,
                tof_front=tof_status,
            ),
        )


class MapAdapter:
    """
    Adapter converting ROS2 nav_msgs/OccupancyGrid into ARACHNID MapData.
    """

    @staticmethod
    def convert_occupancy_grid(raw_map: Dict[str, Any]) -> MapData:
        info = raw_map.get("info", {})
        origin = info.get("origin", raw_map.get("origin", {}))
        pos = origin.get("position", origin)

        return MapData(
            resolution_m_per_cell=float(info.get("resolution", raw_map.get("resolution_m_per_cell", 0.05))),
            width=int(info.get("width", raw_map.get("width", 20))),
            height=int(info.get("height", raw_map.get("height", 20))),
            origin=Point2D(
                x=float(pos.get("x", 0.0)),
                y=float(pos.get("y", 0.0)),
            ),
            data=list(raw_map.get("data", [0] * (20 * 20))),
        )


class NavigationAdapter:
    """
    Adapter converting ROS2 Path and Navigation Action status into NavigationData.
    """

    @staticmethod
    def convert_navigation_data(raw_nav: Dict[str, Any]) -> NavigationData:
        goal_raw = raw_nav.get("goal")
        goal = None
        if goal_raw:
            goal = Point2D(x=float(goal_raw.get("x", 0.0)), y=float(goal_raw.get("y", 0.0)))

        path_raw = raw_nav.get("path", [])
        path: List[Point2D] = []
        for pt in path_raw:
            if isinstance(pt, dict):
                path.append(Point2D(x=float(pt.get("x", 0.0)), y=float(pt.get("y", 0.0))))
            elif hasattr(pt, "x") and hasattr(pt, "y"):
                path.append(Point2D(x=float(pt.x), y=float(pt.y)))

        return NavigationData(
            status=str(raw_nav.get("status", "IDLE")),
            goal=goal,
            path=path,
        )


class ExplorationAdapter:
    """
    Adapter converting ROS2 Frontier Exploration topics into ExplorationData.
    """

    @staticmethod
    def convert_exploration_data(raw_exp: Dict[str, Any]) -> ExplorationData:
        goal_raw = raw_exp.get("current_goal")
        goal = None
        if goal_raw:
            goal = Point2D(x=float(goal_raw.get("x", 0.0)), y=float(goal_raw.get("y", 0.0)))

        return ExplorationData(
            status=str(raw_exp.get("status", "IDLE")),
            explored_percent=float(raw_exp.get("explored_percent", 0.0)),
            frontier_count=int(raw_exp.get("frontier_count", 0)),
            current_goal=goal,
        )


class CommandAdapter:
    """
    Adapter converting ARACHNID VelocityCommand into ROS2 geometry_msgs/Twist format.
    """

    @staticmethod
    def to_twist_dict(linear_mps: float, angular_rads: float) -> Dict[str, Any]:
        return {
            "linear": {"x": float(linear_mps), "y": 0.0, "z": 0.0},
            "angular": {"x": 0.0, "y": 0.0, "z": float(angular_rads)},
        }
