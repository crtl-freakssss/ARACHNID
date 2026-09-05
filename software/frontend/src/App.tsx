import React, { useEffect, useCallback } from 'react';
import { RoverProvider, useRover } from './hooks/useRover';
import { LiveMap } from './components/LiveMap';

/* ─── Tiny SVG arrows ─── */
const ArrowUp = () => (
  <svg width="18" height="18" viewBox="0 0 18 18" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M4 11l5-5 5 5"/></svg>
);
const ArrowDown = () => (
  <svg width="18" height="18" viewBox="0 0 18 18" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M4 7l5 5 5-5"/></svg>
);
const ArrowLeft = () => (
  <svg width="18" height="18" viewBox="0 0 18 18" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M11 4l-5 5 5 5"/></svg>
);
const ArrowRight = () => (
  <svg width="18" height="18" viewBox="0 0 18 18" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M7 4l5 5-5 5"/></svg>
);

/* ═══════════════════════════════════════════════
   SECTION LABEL — reusable tiny heading
   ═══════════════════════════════════════════════ */
const SectionLabel: React.FC<{ children: React.ReactNode }> = ({ children }) => (
  <h3 style={{
    fontSize: 10, fontWeight: 600, letterSpacing: '0.1em',
    color: '#9e9e9e', marginBottom: 10, textTransform: 'uppercase',
  }}>
    {children}
  </h3>
);

/* ═══════════════════════════════════════════════
   STAT — label + value pair
   ═══════════════════════════════════════════════ */
const Stat: React.FC<{ label: string; value: string; color?: string; mono?: boolean }> = ({
  label, value, color = '#1a1a1a', mono = true,
}) => (
  <div style={{ display: 'flex', flexDirection: 'column', gap: 2 }}>
    <span style={{ fontSize: 10, fontWeight: 600, letterSpacing: '0.08em', color: '#bdbdbd' }}>
      {label}
    </span>
    <span className={mono ? 'mono' : ''} style={{
      fontSize: 20, fontWeight: 600, color, lineHeight: 1.15,
    }}>
      {value}
    </span>
  </div>
);

/* ═══════════════════════════════════════════════
   HEADER
   ═══════════════════════════════════════════════ */
const Header: React.FC = () => {
  const { status, connectionState } = useRover();
  const connected = connectionState === 'connected' && status.connected;
  const batteryStr = status.battery_percent >= 0 ? `${Math.round(status.battery_percent)}%` : '--';

  return (
    <header style={{
      position: 'sticky', top: 0, zIndex: 40,
      background: '#fff',
      borderBottom: '1px solid #eee',
      padding: '0 40px',
      height: 52,
      display: 'flex', alignItems: 'center', justifyContent: 'space-between',
    }}>
      <span style={{
        fontWeight: 700, fontSize: 14, letterSpacing: '0.1em', color: '#1a2b5f',
      }}>
        ARACHNID
      </span>

      <div style={{
        display: 'flex', alignItems: 'center', gap: 24,
        fontSize: 11, fontWeight: 500, color: '#9e9e9e',
      }}>
        <span style={{ display: 'flex', alignItems: 'center', gap: 6 }}>
          <span style={{
            width: 6, height: 6, borderRadius: '50%',
            background: connected ? '#16a34a' : '#d62828',
          }} />
          {connected ? 'CONNECTED' : 'DISCONNECTED'}
        </span>
        <span style={{ color: '#1a2b5f', fontWeight: 600 }}>
          {status.mode}
        </span>
        <span className="mono" style={{ fontWeight: 500, color: status.battery_percent >= 0 && status.battery_percent < 20 ? '#d62828' : '#9e9e9e' }}>
          {batteryStr}
        </span>
      </div>
    </header>
  );
};

/* ═══════════════════════════════════════════════
   MISSION STATUS
   ═══════════════════════════════════════════════ */
const MissionStatus: React.FC = () => {
  const { status, explorationData } = useRover();
  const coverage = Math.round(explorationData?.explored_percent ?? 0);
  const frontiers = explorationData?.frontier_count ?? 0;
  const isActive = explorationData?.status === 'ACTIVE' || status.state === 'EXPLORING' || status.state === 'AUTONOMOUS';

  return (
    <section style={{ padding: '20px 40px 12px' }}>
      <div style={{ display: 'flex', alignItems: 'baseline', gap: 14 }}>
        <h2 style={{ fontSize: 16, fontWeight: 700, color: '#1a2b5f', letterSpacing: '-0.01em' }}>
          Autonomous Exploration
        </h2>
        <span style={{
          fontSize: 10, fontWeight: 700, letterSpacing: '0.08em',
          color: isActive ? '#d62828' : '#9e9e9e',
        }}>
          {isActive ? 'ACTIVE' : status.state}
        </span>
      </div>
      <div style={{
        display: 'flex', gap: 28, marginTop: 8,
        fontSize: 12, color: '#757575',
      }}>
        <span>Coverage <strong className="mono" style={{ color: '#1a1a1a', marginLeft: 4 }}>{coverage}%</strong></span>
        <span>Frontiers <strong className="mono" style={{ color: '#1a1a1a', marginLeft: 4 }}>{frontiers}</strong></span>
        {explorationData?.current_goal && (
          <span>
            Target{' '}
            <strong className="mono" style={{ color: '#1a1a1a', marginLeft: 4 }}>
              ({explorationData.current_goal.x.toFixed(1)}, {explorationData.current_goal.y.toFixed(1)})
            </strong>
          </span>
        )}
      </div>
    </section>
  );
};

/* ═══════════════════════════════════════════════
   ROVER STATUS BAR
   ═══════════════════════════════════════════════ */
const RoverStatusBar: React.FC = () => {
  const { status } = useRover();
  const batteryStr = status.battery_percent >= 0 ? `${Math.round(status.battery_percent)}%` : '--';
  const posX = status.pose?.x !== undefined && status.pose?.x !== null ? status.pose.x.toFixed(2) : '--';
  const posY = status.pose?.y !== undefined && status.pose?.y !== null ? status.pose.y.toFixed(2) : '--';
  const headingStr = status.pose?.theta !== undefined && status.pose?.theta !== null ? `${Math.round(status.pose.theta * (180 / Math.PI))}°` : '--';

  return (
    <section style={{
      padding: '20px 40px',
      display: 'flex', gap: 56, flexWrap: 'wrap',
    }}>
      <Stat label="BATTERY" value={batteryStr} color={status.battery_percent >= 0 && status.battery_percent < 20 ? '#d62828' : '#1a1a1a'} />
      <Stat label="POSITION" value={posX !== '--' && posY !== '--' ? `${posX}, ${posY}` : '--'} />
      <Stat label="HEADING" value={headingStr} />
      <Stat label="VELOCITY" value="--" />
    </section>
  );
};

/* ═══════════════════════════════════════════════
   SENSORS — fixed layout, no overlaps
   ═══════════════════════════════════════════════ */
const Sensors: React.FC = () => {
  const { telemetry } = useRover();

  const fmt = (mm: number | undefined) => (mm != null && mm > 0) ? (mm / 1000).toFixed(2) : '--';
  const getColor = (mm: number | undefined) => {
    if (mm == null || mm <= 0) return '#bdbdbd';
    if (mm < 300) return '#d62828';
    if (mm < 800) return '#d97706';
    return '#1a2b5f';
  };

  const sensors = [
    { id: 'US_FL', val: telemetry?.us_fl_mm },
    { id: 'US_FC', val: telemetry?.us_fc_mm },
    { id: 'US_FR', val: telemetry?.us_fr_mm },
    { id: 'US_L', val: telemetry?.us_l_mm },
    { id: 'US_R', val: telemetry?.us_r_mm },
    { id: 'TOF', val: telemetry?.tof_front_mm },
  ];

  return (
    <div>
      <SectionLabel>Sensors</SectionLabel>

      {/* Top-down rover diagram — structured grid, no absolute positioning */}
      <div style={{
        display: 'grid',
        gridTemplateColumns: '70px 70px 70px',
        gridTemplateRows: 'auto auto auto',
        alignItems: 'center', justifyItems: 'center',
        gap: '12px 0',
        width: 'fit-content',
        marginTop: 10
      }}>
        {/* Row 1: US_FL — US_FC — US_FR */}
        <SensorCell id="US_FL" value={fmt(sensors[0].val)} color={getColor(sensors[0].val)} />
        <SensorCell id="US_FC" value={fmt(sensors[1].val)} color={getColor(sensors[1].val)} />
        <SensorCell id="US_FR" value={fmt(sensors[2].val)} color={getColor(sensors[2].val)} />

        {/* Row 2: US_L — empty — US_R */}
        <SensorCell id="US_L" value={fmt(sensors[3].val)} color={getColor(sensors[3].val)} />
        <div />
        <SensorCell id="US_R" value={fmt(sensors[4].val)} color={getColor(sensors[4].val)} />

        {/* Row 3: empty — Rover + TOF — empty */}
        <div />
        <div style={{
          width: 36, height: 44, borderRadius: 4,
          border: '2px solid #1a2b5f',
          position: 'relative',
          marginTop: 16
        }}>
          {/* Elevated TOF representation above the rover box */}
          <div style={{
             position: 'absolute', top: -34, left: '50%', transform: 'translateX(-50%)',
             display: 'flex', flexDirection: 'column', alignItems: 'center'
          }}>
             <div className="mono" style={{ fontSize: 13, fontWeight: 600, color: '#d62828', lineHeight: 1.2 }}>
                {telemetry?.tof_distance_mm != null && telemetry.tof_distance_mm > 0 ? (telemetry.tof_distance_mm / 1000).toFixed(2) : '--'}
             </div>
             <div className="mono" style={{ fontSize: 10, fontWeight: 500, color: '#d62828', lineHeight: 1.2 }}>
                {telemetry?.tof_angle_deg != null && telemetry?.tof_distance_mm != null && telemetry.tof_distance_mm > 0 ? `${telemetry.tof_angle_deg.toFixed(0)}°` : '--'}
             </div>
             <div style={{
                background: '#d62828', color: '#fff', fontSize: 8, padding: '2px 4px', 
                borderRadius: 2, fontWeight: 700, letterSpacing: '0.04em', whiteSpace: 'nowrap',
                boxShadow: '0 2px 4px rgba(0,0,0,0.15)'
             }}>
                TOF (ELEV)
             </div>
          </div>

          {/* 4 wheel nubs */}
          <div style={{ position: 'absolute', top: -3, left: 4, width: 8, height: 4, background: '#1a2b5f', borderRadius: 1 }} />
          <div style={{ position: 'absolute', top: -3, right: 4, width: 8, height: 4, background: '#1a2b5f', borderRadius: 1 }} />
          <div style={{ position: 'absolute', bottom: -3, left: 4, width: 8, height: 4, background: '#1a2b5f', borderRadius: 1 }} />
          <div style={{ position: 'absolute', bottom: -3, right: 4, width: 8, height: 4, background: '#1a2b5f', borderRadius: 1 }} />
          {/* Direction arrow */}
          <div style={{
            position: 'absolute', top: 14, left: '50%', transform: 'translateX(-50%)',
            width: 0, height: 0,
            borderLeft: '4px solid transparent', borderRight: '4px solid transparent',
            borderBottom: '6px solid #1a2b5f',
          }} />
        </div>
        <div />
      </div>
    </div>
  );
};

const SensorCell: React.FC<{ id: string; value: string; color: string }> = ({ id, value, color }) => (
  <div style={{ textAlign: 'center', padding: '2px 0' }}>
    <div className="mono" style={{ fontSize: 13, fontWeight: 600, color, lineHeight: 1.2 }}>
      {value}
    </div>
    <div style={{ fontSize: 8, color: '#bdbdbd', letterSpacing: '0.04em' }}>{id}</div>
  </div>
);

/* ═══════════════════════════════════════════════
   NAVIGATION
   ═══════════════════════════════════════════════ */
const Navigation: React.FC = () => {
  const { navigationData } = useRover();
  const navStatus = navigationData?.status ?? 'IDLE';
  const isNavigating = navStatus === 'NAVIGATING';
  const waypoints = navigationData?.path?.length ?? 0;
  const goalText = navigationData?.goal
    ? `(${navigationData.goal.x.toFixed(1)}, ${navigationData.goal.y.toFixed(1)})`
    : '—';

  const progress = isNavigating && waypoints > 0 ? 100 : 0;

  return (
    <div>
      <SectionLabel>Navigation</SectionLabel>

      <div style={{ display: 'flex', alignItems: 'baseline', gap: 8, marginBottom: 10 }}>
        <span style={{
          fontSize: 12, fontWeight: 600,
          color: isNavigating ? '#d62828' : '#1a2b5f',
        }}>
          {navStatus}
        </span>
      </div>

      <div style={{ display: 'flex', gap: 28, fontSize: 12, color: '#757575', marginBottom: 10 }}>
        <span>Target <strong className="mono" style={{ color: '#1a1a1a', marginLeft: 4 }}>{goalText}</strong></span>
        <span>Waypoints <strong className="mono" style={{ color: '#1a1a1a', marginLeft: 4 }}>{waypoints}</strong></span>
      </div>

      {/* Progress bar */}
      <div style={{
        height: 3, background: '#f0f0f0', borderRadius: 2, overflow: 'hidden',
        maxWidth: 200,
      }}>
        <div style={{
          height: '100%', width: `${progress}%`,
          background: '#d62828', borderRadius: 2,
          transition: 'width 0.6s ease',
        }} />
      </div>
    </div>
  );
};

/* ═══════════════════════════════════════════════
   EXPLORATION
   ═══════════════════════════════════════════════ */
const Exploration: React.FC = () => {
  const { explorationData, status } = useRover();
  const isActive = explorationData?.status === 'ACTIVE' || status.state === 'EXPLORING';
  const coverage = Math.round(explorationData?.explored_percent ?? 0);
  const frontiers = explorationData?.frontier_count ?? 0;
  const target = explorationData?.current_goal
    ? `(${explorationData.current_goal.x.toFixed(1)}, ${explorationData.current_goal.y.toFixed(1)})`
    : '—';

  return (
    <div>
      <SectionLabel>Exploration</SectionLabel>

      <div style={{ display: 'flex', alignItems: 'baseline', gap: 8, marginBottom: 10 }}>
        <span style={{
          fontSize: 12, fontWeight: 600,
          color: isActive ? '#d62828' : '#9e9e9e',
        }}>
          {isActive ? 'ACTIVE' : 'IDLE'}
        </span>
      </div>

      <div style={{ display: 'flex', flexDirection: 'column', gap: 4, fontSize: 12, color: '#757575' }}>
        <span>Coverage <strong className="mono" style={{ color: '#1a1a1a', marginLeft: 4 }}>{coverage}%</strong></span>
        <span>Frontiers <strong className="mono" style={{ color: '#1a1a1a', marginLeft: 4 }}>{frontiers}</strong></span>
        <span>Current Target <strong className="mono" style={{ color: '#1a1a1a', marginLeft: 4 }}>{target}</strong></span>
      </div>
    </div>
  );
};

/* ═══════════════════════════════════════════════
   CONTROLS
   ═══════════════════════════════════════════════ */
const Controls: React.FC = () => {
  const { sendCommand, stopRover, setMode, status, isEmergencyStopped } = useRover();

  const btn: React.CSSProperties = {
    width: 40, height: 40, borderRadius: 4,
    border: '1px solid #e0e0e0', background: '#fff',
    cursor: 'pointer', display: 'flex',
    alignItems: 'center', justifyContent: 'center',
    color: '#1a2b5f', transition: 'background 0.12s, border-color 0.12s',
  };

  const handleKey = useCallback((e: KeyboardEvent) => {
    if (['INPUT', 'SELECT', 'TEXTAREA'].includes((e.target as HTMLElement)?.tagName)) return;
    if (isEmergencyStopped) return;
    switch (e.key) {
      case 'w': case 'W': case 'ArrowUp': e.preventDefault(); sendCommand(0.3, 0); break;
      case 's': case 'S': case 'ArrowDown': e.preventDefault(); sendCommand(-0.3, 0); break;
      case 'a': case 'A': case 'ArrowLeft': e.preventDefault(); sendCommand(0, 0.5); break;
      case 'd': case 'D': case 'ArrowRight': e.preventDefault(); sendCommand(0, -0.5); break;
      case ' ': e.preventDefault(); stopRover(); break;
    }
  }, [sendCommand, stopRover, isEmergencyStopped]);

  useEffect(() => {
    window.addEventListener('keydown', handleKey);
    return () => window.removeEventListener('keydown', handleKey);
  }, [handleKey]);

  return (
    <div>
      <SectionLabel>Controls</SectionLabel>

      <div style={{ display: 'flex', alignItems: 'flex-start', gap: 28, flexWrap: 'wrap' }}>
        {/* D-Pad */}
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 40px)', gap: 3 }}>
          <div />
          <button style={btn} onClick={() => sendCommand(0.3, 0)} disabled={isEmergencyStopped}><ArrowUp /></button>
          <div />
          <button style={btn} onClick={() => sendCommand(0, 0.5)} disabled={isEmergencyStopped}><ArrowLeft /></button>
          <button
            style={{ ...btn, background: '#d62828', color: '#fff', border: 'none', fontSize: 8, fontWeight: 700, letterSpacing: '0.04em' }}
            onClick={stopRover}
          >STOP</button>
          <button style={btn} onClick={() => sendCommand(0, -0.5)} disabled={isEmergencyStopped}><ArrowRight /></button>
          <div />
          <button style={btn} onClick={() => sendCommand(-0.3, 0)} disabled={isEmergencyStopped}><ArrowDown /></button>
          <div />
        </div>

        {/* Mode toggle */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: 4 }}>
          {(['MANUAL', 'AUTONOMOUS'] as const).map((m) => (
            <button key={m} onClick={() => setMode(m)} style={{
              padding: '7px 18px', borderRadius: 4, fontSize: 10, fontWeight: 600,
              letterSpacing: '0.06em', cursor: 'pointer',
              border: status.mode === m ? '1px solid #1a2b5f' : '1px solid #e0e0e0',
              background: status.mode === m ? '#1a2b5f' : '#fff',
              color: status.mode === m ? '#fff' : '#757575',
              transition: 'all 0.15s',
            }}>
              {m}
            </button>
          ))}
        </div>
      </div>
    </div>
  );
};

/* ═══════════════════════════════════════════════
   EMERGENCY STOP — persistent bottom-right
   ═══════════════════════════════════════════════ */
const EStopButton: React.FC = () => {
  const { triggerEmergencyStop } = useRover();

  return (
    <button
      onClick={triggerEmergencyStop}
      style={{
        position: 'fixed', bottom: 24, right: 24, zIndex: 50,
        padding: '10px 20px', borderRadius: 6,
        background: '#d62828', color: '#fff', border: 'none',
        fontSize: 11, fontWeight: 700, letterSpacing: '0.06em',
        cursor: 'pointer', boxShadow: '0 2px 8px rgba(214,40,40,0.2)',
      }}
    >
      EMERGENCY STOP
    </button>
  );
};

/* ═══════════════════════════════════════════════
   E-STOP OVERLAY (when active)
   ═══════════════════════════════════════════════ */
const EStopOverlay: React.FC = () => {
  const { status, resetEmergencyStop } = useRover();
  if (status.state !== 'EMERGENCY_STOP') return null;

  return (
    <div style={{
      position: 'fixed', inset: 0, zIndex: 100,
      background: 'rgba(255,255,255,0.97)',
      display: 'flex', flexDirection: 'column',
      alignItems: 'center', justifyContent: 'center', gap: 20,
    }}>
      <div style={{
        width: 64, height: 64, borderRadius: '50%', background: '#d62828',
        display: 'flex', alignItems: 'center', justifyContent: 'center',
      }}>
        <span style={{ color: '#fff', fontSize: 28, fontWeight: 700, lineHeight: 1 }}>!</span>
      </div>
      <h1 style={{ fontSize: 22, fontWeight: 700, color: '#d62828' }}>
        EMERGENCY STOP ACTIVE
      </h1>
      <p style={{ fontSize: 13, color: '#757575' }}>
        Rover motion disabled · Reset required
      </p>
      <button
        onClick={resetEmergencyStop}
        style={{
          marginTop: 4, padding: '10px 28px', borderRadius: 4,
          border: '1px solid #e0e0e0', background: '#fff',
          fontSize: 12, fontWeight: 600, cursor: 'pointer', color: '#1a1a1a',
        }}
      >
        Reset System
      </button>
    </div>
  );
};

/* ═══════════════════════════════════════════════
   LOGS
   ═══════════════════════════════════════════════ */
const Logs: React.FC = () => {
  const { logs } = useRover();
  const recent = logs.slice(-10).reverse();

  return (
    <section style={{ padding: '20px 40px 40px' }}>
      <SectionLabel>Logs</SectionLabel>
      <div style={{ display: 'flex', flexDirection: 'column', gap: 1 }}>
        {recent.length === 0 && (
          <span style={{ fontSize: 11, color: '#bdbdbd' }}>Waiting for events…</span>
        )}
        {recent.map((log, i) => {
          const t = new Date(log.timestamp_ms);
          const ts = `${String(t.getHours()).padStart(2, '0')}:${String(t.getMinutes()).padStart(2, '0')}:${String(t.getSeconds()).padStart(2, '0')}`;
          const isErr = log.level === 'ERROR' || log.level === 'CRITICAL';
          const isWarn = log.level === 'WARNING' || log.level === 'WARN';
          return (
            <div key={i} style={{ display: 'flex', gap: 14, padding: '3px 0', alignItems: 'baseline' }}>
              <span className="mono" style={{ fontSize: 10, color: '#bdbdbd', flexShrink: 0 }}>{ts}</span>
              <span style={{
                fontSize: 11, color: isErr ? '#d62828' : isWarn ? '#d97706' : '#757575',
              }}>
                {log.message}
              </span>
            </div>
          );
        })}
      </div>
    </section>
  );
};

/* ═══════════════════════════════════════════════
   HR — thin divider
   ═══════════════════════════════════════════════ */
const Hr = () => <div style={{ borderTop: '1px solid #f0f0f0', margin: '0 40px' }} />;

/* ═══════════════════════════════════════════════
   MAIN LAYOUT
   ═══════════════════════════════════════════════ */
const AppContent: React.FC = () => {
  return (
    <div style={{ maxWidth: 1120, margin: '0 auto' }}>
      <Header />
      <EStopOverlay />
      <EStopButton />

      <MissionStatus />

      {/* Live Map — visual centerpiece */}
      <section style={{ padding: '0 40px 20px' }}>
        <LiveMap />
      </section>

      <RoverStatusBar />

      <Hr />

      {/* Two-column info row on desktop */}
      <section style={{
        padding: '20px 40px',
        display: 'grid',
        gridTemplateColumns: 'repeat(auto-fit, minmax(240px, 1fr))',
        gap: '24px 48px',
      }}>
        <Sensors />
        <Navigation />
        <Exploration />
        <Controls />
      </section>

      <Hr />

      <Logs />
    </div>
  );
};

export const App: React.FC = () => (
  <RoverProvider>
    <AppContent />
  </RoverProvider>
);

export default App;
