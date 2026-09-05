/**
 * ARACHNID Rover Shared Types
 * Strictly derived from B1 Configuration Contracts & B2 Schemas
 */

export type SensorStatus =
  | 'OK'
  | 'TIMEOUT'
  | 'OUT_OF_RANGE'
  | 'DISCONNECTED'
  | 'INVALID';

export type RoverMode = 'MANUAL' | 'AUTONOMOUS';

export type CommandSource = 'MANUAL' | 'AUTONOMY' | 'SYSTEM';

export type RoverState =
  | 'DISCONNECTED'
  | 'CONNECTING'
  | 'IDLE'
  | 'MANUAL'
  | 'AUTONOMOUS'
  | 'NAVIGATING'
  | 'EXPLORING'
  | 'EMERGENCY_STOP'
  | 'FAULT';

export interface SensorStatusData {
  us_fc: SensorStatus;
  us_fl: SensorStatus;
  us_fr: SensorStatus;
  us_l: SensorStatus;
  us_r: SensorStatus;
  tof_front: SensorStatus;

  us_front?: SensorStatus;
  us_45_left?: SensorStatus;
  us_45_right?: SensorStatus;
  us_left?: SensorStatus;
  us_right?: SensorStatus;
}

export interface ToFScanData {
  angle_deg: number;
  distance_mm: number;
  valid?: boolean;
}

export interface Telemetry {
  timestamp_ms: number;
  seq: number;
  us_fc_mm: number;
  us_fl_mm: number;
  us_fr_mm: number;
  us_l_mm: number;
  us_r_mm: number;
  us_front_mm?: number;
  us_45_left_mm?: number;
  us_45_right_mm?: number;
  us_left_mm?: number;
  us_right_mm?: number;
  tof_front_mm: number;
  tof_angle_deg?: number | null;
  tof_distance_mm?: number | null;
  tof_scan?: ToFScanData | null;
  sensor_status: SensorStatusData;
}

export interface RoverStatus {
  connected: boolean;
  state: RoverState;
  mode: RoverMode;
  battery_percent: number;
  pose?: Pose2D | null;
}

export interface HealthResponse {
  status: string;
  backend: boolean;
  hardware_connected?: boolean;
  ros2_connected?: boolean;
}

export interface ModeRequest {
  mode: RoverMode;
}

export interface ModeResponse {
  success: boolean;
  mode: RoverMode;
}

export interface VelocityCommand {
  command_id: string;
  timestamp_ms: number;
  linear_mps: number;
  angular_rads: number;
  source: CommandSource;
}

export type CommandRequest = VelocityCommand;

export interface CommandResponse {
  success: boolean;
  command_id: string;
  timestamp_ms?: number;
  error?: string | null;
}

export interface StopResponse {
  success: boolean;
  stopped: boolean;
}

export interface EmergencyStopResponse {
  success: boolean;
  emergency_stop: boolean;
}

export interface Point2D {
  x: number;
  y: number;
}

export interface Pose2D {
  x: number;
  y: number;
  theta: number;
}

export interface MapData {
  resolution_m_per_cell: number;
  width: number;
  height: number;
  origin: Point2D;
  data: number[];
}

export interface NavigationData {
  status: string;
  goal: Point2D | null;
  path: Point2D[];
}

export interface ExplorationData {
  status: string;
  explored_percent: number;
  frontier_count: number;
  current_goal: Point2D | null;
}

export interface LogEntry {
  timestamp_ms: number;
  level: string;
  message: string;
  module?: string;
}

export interface LogsResponse {
  logs: LogEntry[];
}

export interface WebSocketEnvelope<T = any> {
  type: string;
  timestamp_ms: number;
  seq?: number;
  data: T;
}

export type ConnectionState = 'connected' | 'connecting' | 'disconnected' | 'stale' | 'error';
