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
    ToFScanData,
)

# Hardware Range Limits (mm)
MAX_ULTRASONIC_RANGE_MM = 4000.0
MIN_ULTRASONIC_RANGE_MM = 20.0
MAX_TOF_RANGE_MM = 2000.0
MIN_TOF_RANGE_MM = 10.0


class SensorAdapter:
    """
    Adapter and validator for ARACHNID 5x Ultrasonic + 1x Scanning ToF distance sensors.
    """

    @staticmethod
    def validate_sensor_reading(
        val_mm: Optional[float],
        min_range_mm: float,
        max_range_mm: float,
    ) -> tuple[float, SensorStatus]:
        if val_mm is None or val_mm < 0:
            return -1.0, SensorStatus.DISCONNECTED

        # 999 sentinel from ESP32 firmware represents disconnected or no-echo
        if val_mm >= 999.0 and val_mm <= 999.5:
            return -1.0, SensorStatus.TIMEOUT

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
        u_dict = raw.get("ultrasonic", {}) if isinstance(raw.get("ultrasonic"), dict) else {}

        # 0. Ultrasonic Front (us_front / us_fc)
        us_fc_raw = raw.get("us_front_mm", raw.get("us_front", u_dict.get("front_mm", raw.get("us_fc_mm", raw.get("us_fc", -1.0)))))
        us_fc_mm, us_fc_status = cls.validate_sensor_reading(
            us_fc_raw, MIN_ULTRASONIC_RANGE_MM, MAX_ULTRASONIC_RANGE_MM
        )

        # 1. Ultrasonic 45-Left (us_45_left / us_fl)
        us_fl_raw = raw.get("us_45_left_mm", raw.get("us_45_left", u_dict.get("front_left_45_mm", raw.get("us_fl_mm", raw.get("us_fl", -1.0)))))
        us_fl_mm, us_fl_status = cls.validate_sensor_reading(
            us_fl_raw, MIN_ULTRASONIC_RANGE_MM, MAX_ULTRASONIC_RANGE_MM
        )

        # 2. Ultrasonic 45-Right (us_45_right / us_fr)
        us_fr_raw = raw.get("us_45_right_mm", raw.get("us_45_right", u_dict.get("front_right_45_mm", raw.get("us_fr_mm", raw.get("us_fr", -1.0)))))
        us_fr_mm, us_fr_status = cls.validate_sensor_reading(
            us_fr_raw, MIN_ULTRASONIC_RANGE_MM, MAX_ULTRASONIC_RANGE_MM
        )

        # 3. Ultrasonic Left (us_left / us_l)
        us_l_raw = raw.get("us_left_mm", raw.get("us_left", u_dict.get("left_mm", raw.get("us_l_mm", raw.get("us_l", -1.0)))))
        us_l_mm, us_l_status = cls.validate_sensor_reading(
            us_l_raw, MIN_ULTRASONIC_RANGE_MM, MAX_ULTRASONIC_RANGE_MM
        )

        # 4. Ultrasonic Right (us_right / us_r)
        us_r_raw = raw.get("us_right_mm", raw.get("us_right", u_dict.get("right_mm", raw.get("us_r_mm", raw.get("us_r", -1.0)))))
        us_r_mm, us_r_status = cls.validate_sensor_reading(
            us_r_raw, MIN_ULTRASONIC_RANGE_MM, MAX_ULTRASONIC_RANGE_MM
        )

        # 5. Time-of-Flight Front
        tof_dict = raw.get("tof_scan", {}) if isinstance(raw.get("tof_scan"), dict) else {}
        tof_raw = raw.get("tof_front_mm", raw.get("tof_front", tof_dict.get("distance_mm", raw.get("tof_distance_mm", raw.get("tof", -1.0)))))
        # If centimeters transmitted, convert to mm
        if "distance_cm" in tof_dict:
            tof_raw = float(tof_dict["distance_cm"]) * 10.0
        elif "tof_distance_cm" in raw:
            tof_raw = float(raw["tof_distance_cm"]) * 10.0

        tof_mm, tof_status = cls.validate_sensor_reading(
            tof_raw, MIN_TOF_RANGE_MM, MAX_TOF_RANGE_MM
        )

        # 6. Scanning ToF Angle and Distance
        tof_angle: Optional[float] = None
        if "tof_angle_deg" in raw:
            tof_angle = float(raw["tof_angle_deg"])
        elif "angle_deg" in tof_dict:
            tof_angle = float(tof_dict["angle_deg"])

        tof_scan_obj = None
        if tof_angle is not None:
            is_valid = (tof_mm >= MIN_TOF_RANGE_MM and tof_mm <= MAX_TOF_RANGE_MM and tof_status == SensorStatus.OK)
            tof_scan_obj = ToFScanData(
                angle_deg=tof_angle,
                distance_mm=tof_mm,
                valid=is_valid,
            )

        return Telemetry(
            timestamp_ms=raw.get("timestamp_ms", now_ms),
            seq=seq,
            us_fc_mm=us_fc_mm,
            us_fl_mm=us_fl_mm,
            us_fr_mm=us_fr_mm,
            us_l_mm=us_l_mm,
            us_r_mm=us_r_mm,
            us_front_mm=us_fc_mm,
            us_45_left_mm=us_fl_mm,
            us_45_right_mm=us_fr_mm,
            us_left_mm=us_l_mm,
            us_right_mm=us_r_mm,
            tof_front_mm=tof_mm,
            tof_angle_deg=tof_angle,
            tof_distance_mm=tof_mm if tof_angle is not None else None,
            tof_scan=tof_scan_obj,
            sensor_status=SensorStatusData(
                us_fc=us_fc_status,
                us_fl=us_fl_status,
                us_fr=us_fr_status,
                us_l=us_l_status,
                us_r=us_r_status,
                us_front=us_fc_status,
                us_45_left=us_fl_status,
                us_45_right=us_fr_status,
                us_left=us_l_status,
                us_right=us_r_status,
                tof_front=tof_status,
            ),
        )


class MapAdapter:
    """
    Adapter converting JSON OccupancyGrid into ARACHNID MapData.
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
    Adapter converting JSON Path and Navigation Action status into NavigationData.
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
    Adapter converting JSON Frontier Exploration topics into ExplorationData.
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



