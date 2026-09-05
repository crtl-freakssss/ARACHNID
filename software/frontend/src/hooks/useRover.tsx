import React, { createContext, useContext, useEffect, useState, useCallback, ReactNode } from 'react';
import { apiService } from '../services/api';
import { wsService } from '../services/websocket';
import type {
  CommandSource,
  ConnectionState,
  ExplorationData,
  LogEntry,
  MapData,
  NavigationData,
  RoverMode,
  RoverStatus,
  Telemetry,
  ToFScanData,
} from '../types/index';

interface RoverContextType {
  status: RoverStatus;
  telemetry: Telemetry | null;
  tofScan: ToFScanData | null;
  mapData: MapData | null;
  navigationData: NavigationData | null;
  explorationData: ExplorationData | null;
  logs: LogEntry[];
  connectionState: ConnectionState;
  connectionAgeMs: number;
  isEmergencyStopped: boolean;
  setMode: (mode: RoverMode) => Promise<boolean>;
  sendCommand: (linear_mps: number, angular_rads: number, source?: CommandSource) => Promise<boolean>;
  stopRover: () => Promise<boolean>;
  triggerEmergencyStop: () => Promise<boolean>;
  resetEmergencyStop: () => Promise<boolean>;
  refreshStatus: () => Promise<void>;
}

const defaultStatus: RoverStatus = {
  connected: false,
  state: 'DISCONNECTED',
  mode: 'MANUAL',
  battery_percent: -1,
};

const RoverContext = createContext<RoverContextType | undefined>(undefined);

export const RoverProvider: React.FC<{ children: ReactNode }> = ({ children }) => {
  const [status, setStatus] = useState<RoverStatus>(defaultStatus);
  const [telemetry, setTelemetry] = useState<Telemetry | null>(null);
  const [tofScan, setTofScan] = useState<ToFScanData | null>(null);
  const [mapData, setMapData] = useState<MapData | null>(null);
  const [navigationData, setNavigationData] = useState<NavigationData | null>(null);
  const [explorationData, setExplorationData] = useState<ExplorationData | null>(null);
  const [logs, setLogs] = useState<LogEntry[]>([]);
  const [connectionState, setConnectionState] = useState<ConnectionState>('connecting');
  const [connectionAgeMs, setConnectionAgeMs] = useState<number>(-1);

  const isEmergencyStopped = status.state === 'EMERGENCY_STOP';

  // Initial HTTP poll to populate baseline state
  const refreshStatus = useCallback(async () => {
    try {
      const [s, t, m, n, e, l] = await Promise.allSettled([
        apiService.getRoverStatus(),
        apiService.getTelemetry(),
        apiService.getMap(),
        apiService.getNavigation(),
        apiService.getExploration(),
        apiService.getLogs(),
      ]);

      if (s.status === 'fulfilled') setStatus(s.value);
      if (t.status === 'fulfilled') setTelemetry(t.value);
      if (m.status === 'fulfilled') setMapData(m.value);
      if (n.status === 'fulfilled') setNavigationData(n.value);
      if (e.status === 'fulfilled') setExplorationData(e.value);
      if (l.status === 'fulfilled') setLogs(l.value.logs || []);
    } catch {
      // Ignored during connection transitions
    }
  }, []);

  useEffect(() => {
    // Initial fetch
    refreshStatus();

    // Connect WebSocket
    wsService.connect();

    const unsubState = wsService.onStateChange((state, age) => {
      setConnectionState(state);
      setConnectionAgeMs(age);
    });

    const unsubRoverStatus = wsService.subscribe<RoverStatus>('rover_status', (data) => {
      setStatus((prev) => ({ ...prev, ...data }));
    });

    const unsubTelemetry = wsService.subscribe<Telemetry>('sensor_telemetry', (data) => {
      setTelemetry(data);
    });

    const unsubTofScan = wsService.subscribe<ToFScanData>('tof_scan', (data) => {
      setTofScan(data);
    });

    const unsubBattery = wsService.subscribe<{ battery_percent: number }>('battery_update', (data) => {
      setStatus((prev) => ({ ...prev, battery_percent: data.battery_percent }));
    });

    const unsubMap = wsService.subscribe<MapData>('map_update', (data) => {
      setMapData(data);
    });

    const unsubNav = wsService.subscribe<NavigationData>('navigation_update', (data) => {
      setNavigationData(data);
    });

    const unsubExp = wsService.subscribe<ExplorationData>('exploration_update', (data) => {
      setExplorationData(data);
    });

    const unsubLogs = wsService.subscribe<LogEntry>('log_event', (data) => {
      setLogs((prev) => [...prev.slice(-499), data]);
    });

    const unsubSafety = wsService.subscribe<{ state: string }>('safety_event', (data) => {
      if (data.state === 'EMERGENCY_STOP') {
        setStatus((prev) => ({ ...prev, state: 'EMERGENCY_STOP' }));
      }
    });

    return () => {
      unsubState();
      unsubRoverStatus();
      unsubTelemetry();
      unsubTofScan();
      unsubBattery();
      unsubMap();
      unsubNav();
      unsubExp();
      unsubLogs();
      unsubSafety();
      wsService.disconnect();
    };
  }, [refreshStatus]);

  const setMode = useCallback(async (mode: RoverMode): Promise<boolean> => {
    try {
      const res = await apiService.setRoverMode(mode);
      if (res.success) {
        setStatus((prev) => ({ ...prev, mode: res.mode }));
        return true;
      }
      return false;
    } catch (err) {
      console.error('Failed to change rover mode:', err);
      return false;
    }
  }, []);

  const sendCommand = useCallback(
    async (linear_mps: number, angular_rads: number, source: CommandSource = 'MANUAL'): Promise<boolean> => {
      if (status.state === 'EMERGENCY_STOP') {
        console.warn('Cannot send command while in EMERGENCY_STOP state');
        return false;
      }
      try {
        const cmd = {
          command_id: `cmd-${Date.now()}-${Math.random().toString(36).substr(2, 4)}`,
          timestamp_ms: Date.now(),
          linear_mps,
          angular_rads,
          source,
        };
        const res = await apiService.sendCommand(cmd);
        return res.success;
      } catch (err) {
        console.error('Failed to send velocity command:', err);
        return false;
      }
    },
    [status.state]
  );

  const stopRover = useCallback(async (): Promise<boolean> => {
    try {
      const res = await apiService.stopRover();
      if (res.success) {
        setStatus((prev) => (prev.state !== 'EMERGENCY_STOP' ? { ...prev, state: 'IDLE' } : prev));
        return true;
      }
      return false;
    } catch (err) {
      console.error('Failed to normal stop:', err);
      return false;
    }
  }, []);

  const triggerEmergencyStop = useCallback(async (): Promise<boolean> => {
    try {
      const res = await apiService.emergencyStop();
      if (res.success) {
        setStatus((prev) => ({ ...prev, state: 'EMERGENCY_STOP' }));
        return true;
      }
      return false;
    } catch (err) {
      console.error('Emergency stop trigger failed:', err);
      return false;
    }
  }, []);

  const resetEmergencyStop = useCallback(async (): Promise<boolean> => {
    try {
      const res = await apiService.resetEmergencyStop();
      if (res.success) {
        setStatus((prev) => ({ ...prev, state: 'IDLE', mode: 'MANUAL' }));
        return true;
      }
      return false;
    } catch (err) {
      console.error('Emergency stop reset failed:', err);
      return false;
    }
  }, []);

  return (
    <RoverContext.Provider
      value={{
        status,
        telemetry,
        tofScan,
        mapData,
        navigationData,
        explorationData,
        logs,
        connectionState,
        connectionAgeMs,
        isEmergencyStopped,
        setMode,
        sendCommand,
        stopRover,
        triggerEmergencyStop,
        resetEmergencyStop,
        refreshStatus,
      }}
    >
      {children}
    </RoverContext.Provider>
  );
};

export const useRover = (): RoverContextType => {
  const context = useContext(RoverContext);
  if (!context) {
    throw new Error('useRover must be used within a RoverProvider');
  }
  return context;
};
