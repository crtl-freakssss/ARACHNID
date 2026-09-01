import React from 'react';
import { useRover } from '../hooks/useRover';

export const SensorsPage: React.FC = () => {
  const { telemetry, status, setMode, sendCommand, stopRover } = useRover();

  const isAutonomous = status?.mode === 'AUTONOMOUS';

  // Format sensor distances in meters
  const usFlM = telemetry?.us_fl_mm ? (telemetry.us_fl_mm / 1000).toFixed(2) + 'm' : '--';
  const usFrM = telemetry?.us_fr_mm ? (telemetry.us_fr_mm / 1000).toFixed(2) + 'm' : '--';
  const tofM = telemetry?.tof_front_mm ? (telemetry.tof_front_mm / 1000).toFixed(2) + 'm' : '--';
  const usLM = telemetry?.us_l_mm ? (telemetry.us_l_mm / 1000).toFixed(2) + 'm' : '--';
  const usRM = telemetry?.us_r_mm ? (telemetry.us_r_mm / 1000).toFixed(2) + 'm' : '--';

  const isLeftWarn = (telemetry?.us_l_mm || 2000) < 1000;
  const isRightWarn = (telemetry?.us_r_mm || 2000) < 1000;

  const handleDrive = (linear: number, angular: number) => {
    sendCommand(linear, angular);
  };

  return (
    <div className="flex flex-col gap-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <h1 className="font-headline-md text-2xl text-[#1a1b21] font-bold">Diagnostics</h1>
        <span className="font-label-caps text-xs text-[#45464f] bg-[#e8e7ef] px-2.5 py-1 rounded">
          V 2.1.4
        </span>
      </div>

      {/* Spatial Array Card */}
      <div className="bg-[#ffffff] rounded-xl p-5 shadow-[0_2px_8px_rgba(0,0,0,0.03)] border border-[#e2e2e9] relative overflow-hidden">
        {/* Radial Web Pattern SVG */}
        <svg
          className="absolute inset-0 w-full h-full opacity-15 pointer-events-none"
          preserveAspectRatio="none"
          viewBox="0 0 100 100"
        >
          <g fill="none" stroke="#395aac" strokeWidth="0.5">
            <circle cx="50" cy="50" r="12" />
            <circle cx="50" cy="50" r="26" />
            <circle cx="50" cy="50" r="40" />
            <path d="M50 10 L50 90 M10 50 L90 50 M22 22 L78 78 M22 78 L78 22" />
          </g>
        </svg>

        <div className="flex justify-between items-center mb-4 relative z-10">
          <h2 className="font-headline-sm text-base text-[#1a1b21] font-semibold">Spatial Array</h2>
          <span className="font-data-mono-sm text-xs text-[#395aac] font-bold">ARR-01</span>
        </div>

        {/* 2D Rover Chassis & Rays */}
        <div className="relative h-64 w-full flex items-center justify-center">
          {/* Rover Diagram */}
          <div className="relative w-24 h-32 border-2 border-[#000928] rounded-lg flex items-center justify-center z-10 bg-[#ffffff] shadow-sm">
            <div className="absolute -top-1 left-2 w-4 h-2 bg-[#000928] rounded-t-sm" />
            <div className="absolute -top-1 right-2 w-4 h-2 bg-[#000928] rounded-t-sm" />
            <div className="absolute -bottom-1 left-2 w-4 h-2 bg-[#000928] rounded-b-sm" />
            <div className="absolute -bottom-1 right-2 w-4 h-2 bg-[#000928] rounded-b-sm" />
            <span className="font-label-caps text-xs text-[#000928] font-bold">CORE</span>
          </div>

          {/* US_FL (45 deg) */}
          <div className="absolute top-8 left-1/4 w-[45px] h-0.5 bg-[#89a8ff] transform -rotate-45 origin-right flex items-center justify-end pr-2">
            <span className="absolute -top-5 -left-10 font-data-mono-sm text-xs text-[#45464f] transform rotate-45 font-bold">
              {usFlM}
            </span>
          </div>

          {/* US_FR (-45 deg) */}
          <div className="absolute top-8 right-1/4 w-[45px] h-0.5 bg-[#89a8ff] transform rotate-45 origin-left flex items-center justify-start pl-2">
            <span className="absolute -top-5 -right-10 font-data-mono-sm text-xs text-[#45464f] transform -rotate-45 font-bold">
              {usFrM}
            </span>
          </div>

          {/* TOF_FRONT (0 deg straight) */}
          <div className="absolute top-4 left-1/2 w-0.5 h-[55px] bg-[#89a8ff] transform -translate-x-1/2 origin-bottom">
            <span className="absolute -top-6 left-1/2 transform -translate-x-1/2 font-data-mono-sm text-xs text-[#45464f] font-bold whitespace-nowrap">
              {tofM}
            </span>
          </div>

          {/* US_L (Left Flank) */}
          <div
            className={`absolute top-1/2 left-10 w-[65px] h-0.5 transform -translate-y-1/2 origin-right ${
              isLeftWarn ? 'bg-[#d97706]' : 'bg-[#89a8ff]'
            }`}
          >
            <span
              className={`absolute -top-6 left-0 font-data-mono-sm text-xs px-1 rounded font-bold ${
                isLeftWarn ? 'text-[#d97706] bg-[#fef3c7]' : 'text-[#45464f]'
              }`}
            >
              {usLM}
            </span>
            {isLeftWarn && (
              <span className="absolute -bottom-4 left-0 font-label-caps text-[8px] text-[#d97706]">
                WARN
              </span>
            )}
          </div>

          {/* US_R (Right Flank) */}
          <div
            className={`absolute top-1/2 right-10 w-[75px] h-0.5 transform -translate-y-1/2 origin-left ${
              isRightWarn ? 'bg-[#d97706]' : 'bg-[#89a8ff]'
            }`}
          >
            <span
              className={`absolute -top-6 right-0 font-data-mono-sm text-xs px-1 rounded font-bold ${
                isRightWarn ? 'text-[#d97706] bg-[#fef3c7]' : 'text-[#45464f]'
              }`}
            >
              {usRM}
            </span>
          </div>
        </div>
      </div>

      {/* Mode & Controls Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {/* Operation Mode */}
        <div className="bg-[#ffffff] rounded-xl p-4 shadow-[0_2px_8px_rgba(0,0,0,0.03)] border border-[#e2e2e9]">
          <div className="flex justify-between items-center mb-3">
            <h2 className="font-headline-sm text-base text-[#1a1b21] font-semibold">Operation Mode</h2>
            <span className="font-data-mono-sm text-xs text-[#45464f]">SYS-OP</span>
          </div>
          <div className="flex bg-[#ededf5] rounded-lg p-1">
            <button
              onClick={() => setMode('MANUAL')}
              className={`flex-1 py-2 font-label-caps text-xs rounded-md transition-all ${
                !isAutonomous
                  ? 'bg-[#000928] text-white shadow-sm font-bold'
                  : 'bg-transparent text-[#45464f] hover:text-[#000928]'
              }`}
            >
              MANUAL
            </button>
            <button
              onClick={() => setMode('AUTONOMOUS')}
              className={`flex-1 py-2 font-label-caps text-xs rounded-md transition-all ${
                isAutonomous
                  ? 'bg-[#000928] text-white shadow-sm font-bold'
                  : 'bg-transparent text-[#45464f] hover:text-[#000928]'
              }`}
            >
              AUTONOMOUS
            </button>
          </div>
        </div>

        {/* Teleoperation D-Pad */}
        <div className="bg-[#ffffff] rounded-xl p-4 shadow-[0_2px_8px_rgba(0,0,0,0.03)] border border-[#e2e2e9] flex flex-col items-center">
          <div className="w-full flex justify-between items-center mb-2">
            <h2 className="font-headline-sm text-base text-[#1a1b21] font-semibold">Teleoperation</h2>
            <span className="font-data-mono-sm text-xs text-[#45464f]">CTRL-1</span>
          </div>

          <div className="grid grid-cols-3 gap-2 w-48 mt-2">
            <div />
            <button
              onClick={() => handleDrive(0.3, 0.0)}
              className="w-14 h-14 bg-[#ededf5] rounded-lg flex items-center justify-center hover:bg-[#89a8ff] hover:text-[#000928] transition-colors active:scale-95 border border-[#e2e2e9]"
            >
              <span className="material-symbols-outlined">arrow_upward</span>
            </button>
            <div />

            <button
              onClick={() => handleDrive(0.0, 0.5)}
              className="w-14 h-14 bg-[#ededf5] rounded-lg flex items-center justify-center hover:bg-[#89a8ff] hover:text-[#000928] transition-colors active:scale-95 border border-[#e2e2e9]"
            >
              <span className="material-symbols-outlined">arrow_back</span>
            </button>
            <button
              onClick={stopRover}
              className="w-14 h-14 bg-[#ffdad6] text-[#93000a] rounded-lg flex items-center justify-center hover:bg-[#D71920] hover:text-white transition-colors active:scale-95 border-2 border-[#D71920]"
            >
              <span className="font-label-caps text-[10px] font-bold">STOP</span>
            </button>
            <button
              onClick={() => handleDrive(0.0, -0.5)}
              className="w-14 h-14 bg-[#ededf5] rounded-lg flex items-center justify-center hover:bg-[#89a8ff] hover:text-[#000928] transition-colors active:scale-95 border border-[#e2e2e9]"
            >
              <span className="material-symbols-outlined">arrow_forward</span>
            </button>

            <div />
            <button
              onClick={() => handleDrive(-0.3, 0.0)}
              className="w-14 h-14 bg-[#ededf5] rounded-lg flex items-center justify-center hover:bg-[#89a8ff] hover:text-[#000928] transition-colors active:scale-95 border border-[#e2e2e9]"
            >
              <span className="material-symbols-outlined">arrow_downward</span>
            </button>
            <div />
          </div>
        </div>
      </div>

      {/* Telemetry Metrics Grid */}
      <div className="bg-[#ffffff] rounded-xl shadow-[0_2px_8px_rgba(0,0,0,0.03)] border border-[#e2e2e9] overflow-hidden">
        <div className="p-3.5 border-b border-[#e2e2e9] flex justify-between items-center bg-[#f9f9ff]">
          <h2 className="font-headline-sm text-base text-[#1a1b21] font-semibold">Telemetry</h2>
          <span className="font-data-mono-sm text-xs text-[#45464f]">TLM-RAW</span>
        </div>
        <div className="grid grid-cols-2 divide-x divide-y divide-[#e2e2e9]">
          <div className="p-4 flex flex-col">
            <span className="font-label-caps text-[10px] text-[#45464f] mb-1">UPTIME</span>
            <span className="font-data-mono-lg text-[#1a1b21] font-bold">04:12:33</span>
          </div>
          <div className="p-4 flex flex-col">
            <span className="font-label-caps text-[10px] text-[#45464f] mb-1">CORE TEMP</span>
            <span className="font-data-mono-lg text-[#1a1b21] font-bold">42.4°C</span>
          </div>
          <div className="p-4 flex flex-col">
            <span className="font-label-caps text-[10px] text-[#45464f] mb-1">MOTOR CURRENT</span>
            <span className="font-data-mono-lg text-[#1a1b21] font-bold">2.4 A</span>
          </div>
          <div className="p-4 flex flex-col">
            <span className="font-label-caps text-[10px] text-[#45464f] mb-1">SIGNAL STRENGTH</span>
            <div className="flex items-center gap-2">
              <span className="font-data-mono-lg text-[#395aac] font-bold">-68 dBm</span>
              <span className="material-symbols-outlined text-[#395aac] text-sm">wifi</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
