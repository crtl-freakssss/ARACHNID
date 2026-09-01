"""ARACHNID Sensor Interface Node - Person A (Robotics & Autonomy).

Handles serial communication with Sensor ESP32, parses incoming
telemetry, applies digital filters, validates contract schemas, and publishes
to `/sensors/range`, `/imu/data`, and `/robot_errors`.
"""

from typing import Any, Dict, Optional
import json
import math
import time

import rclpy
from rclpy.node import Node
from std_msgs.msg import String

from sensor_interface.filter import LowPassFilter, MedianFilter, MovingAverageFilter
from sensor_interface.serial_parser import (
    ImuPacketValidator,
    RangePacketValidator,
    SerialParser,
)

try:
    import serial
except ImportError:
    serial = None


class SensorNode(Node):
    """ROS2 Node for acquiring and filtering sensor data."""

    def __init__(self):
        super().__init__("sensor_interface_node")

        # Declare configurable parameters
        self.declare_parameter("sensor_port", "COM6")
        self.declare_parameter("baudrate", 115200)
        self.declare_parameter("read_rate_hz", 20.0)
        self.declare_parameter("mock_mode", False)
        self.declare_parameter("timeout_s", 0.1)

        self.sensor_port = self.get_parameter("sensor_port").value
        self.baudrate = self.get_parameter("baudrate").value
        read_rate = float(self.get_parameter("read_rate_hz").value)
        self.mock_mode = bool(self.get_parameter("mock_mode").value)
        self.timeout_s = float(self.get_parameter("timeout_s").value)

        # Filters
        self.fl_filter = MedianFilter(window_size=5)
        self.fr_filter = MedianFilter(window_size=5)
        self.l_filter = MedianFilter(window_size=5)
        self.r_filter = MedianFilter(window_size=5)
        self.tof_filter = MovingAverageFilter(window_size=5)

        self.accel_x_filter = LowPassFilter(alpha=0.25)
        self.accel_y_filter = LowPassFilter(alpha=0.25)
        self.accel_z_filter = LowPassFilter(alpha=0.25)
        self.gyro_x_filter = LowPassFilter(alpha=0.25)
        self.gyro_y_filter = LowPassFilter(alpha=0.25)
        self.gyro_z_filter = LowPassFilter(alpha=0.25)

        # Publishers
        self.range_pub = self.create_publisher(String, "/sensors/range", 10)
        self.imu_pub = self.create_publisher(String, "/imu/data", 10)
        self.error_pub = self.create_publisher(String, "/robot_errors", 10)

        # Serial Connection
        self.serial_conn: Optional[Any] = None
        self.seq = 0
        self._init_serial()

        # Timer
        period = 1.0 / max(1.0, read_rate)
        self.timer = self.create_timer(period, self.timer_callback)

        self.get_logger().info(
            f"Sensor Interface Node started. Port: {self.sensor_port}, "
            f"Baud: {self.baudrate}, MockMode: {self.mock_mode}"
        )

    def _init_serial(self) -> None:
        """Initialize serial connection or switch to mock mode if unavailable."""
        if self.mock_mode:
            self.get_logger().info("Mock mode enabled: Simulating sensor inputs.")
            return

        if serial is None:
            self.get_logger().warn("pyserial module not found. Falling back to mock mode.")
            self.mock_mode = True
            return

        try:
            self.serial_conn = serial.Serial(
                port=self.sensor_port,
                baudrate=self.baudrate,
                timeout=self.timeout_s,
            )
            self.get_logger().info(f"Connected to Sensor ESP32 on {self.sensor_port}")
        except Exception as e:
            self.get_logger().warn(
                f"Could not open serial port {self.sensor_port}: {e}. Running in fallback mode."
            )
            self.publish_error(
                component="sensor_interface",
                code="SERIAL_PORT_UNAVAILABLE",
                severity="WARNING",
                message=f"Serial port {self.sensor_port} failed to open: {e}",
            )
            self.mock_mode = True

    def timer_callback(self) -> None:
        """Periodic loop to read or simulate sensor packets."""
        self.seq += 1

        if self.mock_mode or self.serial_conn is None:
            self.generate_mock_readings()
            return

        self.read_serial_data()

    def read_serial_data(self) -> None:
        """Read and parse lines from physical serial port."""
        try:
            while self.serial_conn and self.serial_conn.in_waiting:
                raw_line = self.serial_conn.readline().decode("utf-8", errors="ignore")
                parsed = SerialParser.parse_line(raw_line)
                if not parsed:
                    continue

                packet_type = parsed.get("type", "")

                if packet_type == "RANGE" or RangePacketValidator.validate(parsed):
                    self.process_range_packet(parsed)
                elif packet_type == "IMU" or ImuPacketValidator.validate(parsed):
                    self.process_imu_packet(parsed)

        except Exception as e:
            self.get_logger().error(f"Error reading serial stream: {e}")
            self.publish_error(
                component="sensor_interface",
                code="SERIAL_READ_ERROR",
                severity="ERROR",
                message=str(e),
            )

    def process_range_packet(self, raw_packet: Dict[str, Any]) -> None:
        """Filter, validate, and publish RangePacket."""
        timestamp_ms = raw_packet.get("timestamp_ms", int(time.time() * 1000))
        seq = raw_packet.get("seq", self.seq)

        filtered_fl = self.fl_filter.update(raw_packet.get("us_fl_mm", 1000.0))
        filtered_fr = self.fr_filter.update(raw_packet.get("us_fr_mm", 1000.0))
        filtered_l = self.l_filter.update(raw_packet.get("us_l_mm", 1000.0))
        filtered_r = self.r_filter.update(raw_packet.get("us_r_mm", 1000.0))
        filtered_tof = self.tof_filter.update(raw_packet.get("tof_front_mm", 1000.0))

        sensor_status = raw_packet.get(
            "sensor_status",
            {
                "us_fl": "OK",
                "us_fr": "OK",
                "us_l": "OK",
                "us_r": "OK",
                "tof_front": "OK",
            },
        )

        packet = RangePacketValidator.build_packet(
            seq=seq,
            us_fl_mm=filtered_fl,
            us_fr_mm=filtered_fr,
            us_l_mm=filtered_l,
            us_r_mm=filtered_r,
            tof_front_mm=filtered_tof,
            sensor_status=sensor_status,
            timestamp_ms=timestamp_ms,
        )

        msg = String()
        msg.data = json.dumps(packet)
        self.range_pub.publish(msg)

    def process_imu_packet(self, raw_packet: Dict[str, Any]) -> None:
        """Filter, validate, and publish ImuPacket."""
        timestamp_ms = raw_packet.get("timestamp_ms", int(time.time() * 1000))
        seq = raw_packet.get("seq", self.seq)

        filtered_ax = self.accel_x_filter.update(raw_packet.get("accel_x_mps2", 0.0))
        filtered_ay = self.accel_y_filter.update(raw_packet.get("accel_y_mps2", 0.0))
        filtered_az = self.accel_z_filter.update(raw_packet.get("accel_z_mps2", 9.81))
        filtered_gx = self.gyro_x_filter.update(raw_packet.get("gyro_x_rads", 0.0))
        filtered_gy = self.gyro_y_filter.update(raw_packet.get("gyro_y_rads", 0.0))
        filtered_gz = self.gyro_z_filter.update(raw_packet.get("gyro_z_rads", 0.0))

        packet = ImuPacketValidator.build_packet(
            seq=seq,
            accel_x_mps2=filtered_ax,
            accel_y_mps2=filtered_ay,
            accel_z_mps2=filtered_az,
            gyro_x_rads=filtered_gx,
            gyro_y_rads=filtered_gy,
            gyro_z_rads=filtered_gz,
            timestamp_ms=timestamp_ms,
        )

        msg = String()
        msg.data = json.dumps(packet)
        self.imu_pub.publish(msg)

    def generate_mock_readings(self) -> None:
        """Generates realistic synthetic sensor packets when offline."""
        now_ms = int(time.time() * 1000)

        # Mock distance readings
        sim_range_packet = RangePacketValidator.build_packet(
            seq=self.seq,
            us_fl_mm=self.fl_filter.update(850.0 + 10.0 * math.sin(self.seq * 0.1)),
            us_fr_mm=self.fr_filter.update(870.0 + 12.0 * math.cos(self.seq * 0.1)),
            us_l_mm=self.l_filter.update(1200.0),
            us_r_mm=self.r_filter.update(1150.0),
            tof_front_mm=self.tof_filter.update(840.0 + 8.0 * math.sin(self.seq * 0.1)),
            sensor_status={
                "us_fl": "OK",
                "us_fr": "OK",
                "us_l": "OK",
                "us_r": "OK",
                "tof_front": "OK",
            },
            timestamp_ms=now_ms,
        )

        # Mock IMU readings
        sim_imu_packet = ImuPacketValidator.build_packet(
            seq=self.seq,
            accel_x_mps2=self.accel_x_filter.update(0.01 * math.sin(self.seq * 0.05)),
            accel_y_mps2=self.accel_y_filter.update(0.01 * math.cos(self.seq * 0.05)),
            accel_z_mps2=self.accel_z_filter.update(9.806),
            gyro_x_rads=self.gyro_x_filter.update(0.0),
            gyro_y_rads=self.gyro_y_filter.update(0.0),
            gyro_z_rads=self.gyro_z_filter.update(0.0),
            timestamp_ms=now_ms,
        )

        range_msg = String()
        range_msg.data = json.dumps(sim_range_packet)
        self.range_pub.publish(range_msg)

        imu_msg = String()
        imu_msg.data = json.dumps(sim_imu_packet)
        self.imu_pub.publish(imu_msg)

    def publish_error(
        self,
        component: str,
        code: str,
        severity: str,
        message: str,
        latched: bool = False,
    ) -> None:
        """Publishes a RobotError packet adhering to contract."""
        error_packet = {
            "timestamp_ms": int(time.time() * 1000),
            "component": component,
            "code": code,
            "severity": severity,
            "message": message,
            "latched": latched,
        }
        msg = String()
        msg.data = json.dumps(error_packet)
        self.error_pub.publish(msg)

    def destroy_node(self) -> None:
        if self.serial_conn and hasattr(self.serial_conn, "is_open") and self.serial_conn.is_open:
            try:
                self.serial_conn.close()
            except Exception:
                pass
        super().destroy_node()


def main(args=None):
    rclpy.init(args=args)
    node = SensorNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()