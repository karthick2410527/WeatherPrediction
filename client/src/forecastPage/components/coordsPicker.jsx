import React, { useState, useRef, useEffect } from 'react';
import { MapPin, RotateCcw, Check, Copy, CornerDownLeft } from 'lucide-react';

// India bounding box: lat 8–35°N, lon 68–97°E
const BOUNDS = {
  minLat: 8,
  maxLat: 35,
  minLon: 68,
  maxLon: 97,
};

const CANVAS_W = 420;
const CANVAS_H = 460;

// Chennai default
const DEFAULT_LAT = 13.08;
const DEFAULT_LON = 80.27;

export function LatLonPicker({ lat, lon, setLat, setLon }) {
  const canvasRef = useRef(null);
  const [isDragging, setIsDragging] = useState(false);
  const [copied, setCopied] = useState(false);
  const [tempLat, setTempLat] = useState(lat);
  const [tempLon, setTempLon] = useState(lon);

  useEffect(() => {
    setTempLat(lat);
    setTempLon(lon);
  }, [lat, lon]);

  // Coordinate <-> canvas conversions
  const latToY = (la) =>
    CANVAS_H - ((la - BOUNDS.minLat) / (BOUNDS.maxLat - BOUNDS.minLat)) * CANVAS_H;
  const lonToX = (lo) =>
    ((lo - BOUNDS.minLon) / (BOUNDS.maxLon - BOUNDS.minLon)) * CANVAS_W;
  const yToLat = (y) =>
    BOUNDS.maxLat - (y / CANVAS_H) * (BOUNDS.maxLat - BOUNDS.minLat);
  const xToLon = (x) =>
    BOUNDS.minLon + (x / CANVAS_W) * (BOUNDS.maxLon - BOUNDS.minLon);

  const clamp = (val, min, max) => Math.max(min, Math.min(max, val));

  // Draw map
  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext('2d');

    // Background
    ctx.fillStyle = '#0f172a';
    ctx.fillRect(0, 0, CANVAS_W, CANVAS_H);

    // Grid
    ctx.strokeStyle = 'rgba(52, 211, 153, 0.1)';
    ctx.lineWidth = 1;
    for (let i = 0; i <= 10; i++) {
      const x = (CANVAS_W / 10) * i;
      const y = (CANVAS_H / 10) * i;
      ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, CANVAS_H); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(CANVAS_W, y); ctx.stroke();
    }

    // Border
    ctx.strokeStyle = 'rgba(52, 211, 153, 0.4)';
    ctx.lineWidth = 2;
    ctx.strokeRect(1, 1, CANVAS_W - 2, CANVAS_H - 2);

    // Axis labels
    ctx.fillStyle = 'rgba(52, 211, 153, 0.6)';
    ctx.font = '10px monospace';
    ctx.textAlign = 'left';
    for (let i = 0; i <= 4; i++) {
      const latVal = BOUNDS.minLat + ((BOUNDS.maxLat - BOUNDS.minLat) / 4) * i;
      const lonVal = BOUNDS.minLon + ((BOUNDS.maxLon - BOUNDS.minLon) / 4) * i;
      ctx.fillText(latVal.toFixed(0) + '°N', 4, latToY(latVal) - 2);
      ctx.textAlign = 'center';
      ctx.fillText(lonVal.toFixed(0) + '°E', lonToX(lonVal), CANVAS_H - 4);
      ctx.textAlign = 'left';
    }

    // Marker glow
    const x = lonToX(tempLon);
    const y = latToY(tempLat);

    const glow = ctx.createRadialGradient(x, y, 0, x, y, 40);
    glow.addColorStop(0, 'rgba(52, 211, 153, 0.25)');
    glow.addColorStop(1, 'rgba(52, 211, 153, 0)');
    ctx.fillStyle = glow;
    ctx.beginPath();
    ctx.arc(x, y, 40, 0, Math.PI * 2);
    ctx.fill();

    // Crosshair lines
    ctx.strokeStyle = 'rgba(52, 211, 153, 0.4)';
    ctx.lineWidth = 1;
    ctx.setLineDash([4, 4]);
    ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, CANVAS_H); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(CANVAS_W, y); ctx.stroke();
    ctx.setLineDash([]);

    // Dot
    ctx.fillStyle = '#34d399';
    ctx.beginPath();
    ctx.arc(x, y, 8, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = '#0f172a';
    ctx.beginPath();
    ctx.arc(x, y, 4, 0, Math.PI * 2);
    ctx.fill();

    // Tooltip
    const tipW = 110;
    const tipH = 36;
    const tipX = x + 12 > CANVAS_W - tipW ? x - tipW - 12 : x + 12;
    const tipY = y - tipH - 8 < 0 ? y + 8 : y - tipH - 8;

    ctx.fillStyle = 'rgba(15, 23, 42, 0.9)';
    ctx.strokeStyle = '#34d399';
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.roundRect(tipX, tipY, tipW, tipH, 6);
    ctx.fill();
    ctx.stroke();

    ctx.fillStyle = '#34d399';
    ctx.font = 'bold 11px monospace';
    ctx.textAlign = 'left';
    ctx.fillText(`Lat: ${tempLat.toFixed(4)}°N`, tipX + 8, tipY + 14);
    ctx.fillText(`Lon: ${tempLon.toFixed(4)}°E`, tipX + 8, tipY + 28);
  }, [tempLat, tempLon]);

  const handleCanvasInteract = (e) => {
    const rect = canvasRef.current.getBoundingClientRect();
    const scaleX = CANVAS_W / rect.width;
    const scaleY = CANVAS_H / rect.height;
    const x = (e.clientX - rect.left) * scaleX;
    const y = (e.clientY - rect.top) * scaleY;
    if (x >= 0 && x <= CANVAS_W && y >= 0 && y <= CANVAS_H) {
      setTempLat(clamp(yToLat(y), BOUNDS.minLat, BOUNDS.maxLat));
      setTempLon(clamp(xToLon(x), BOUNDS.minLon, BOUNDS.maxLon));
    }
  };

  const handleMouseMove = (e) => { if (isDragging) handleCanvasInteract(e); };

  const handleApply = () => {
    if (isNaN(tempLat) || isNaN(tempLon)) return;
    setLat(parseFloat(tempLat.toFixed(4)));
    setLon(parseFloat(tempLon.toFixed(4)));
  };

  const handleReset = () => {
    setTempLat(DEFAULT_LAT);
    setTempLon(DEFAULT_LON);
  };

  const handleCopy = () => {
    navigator.clipboard.writeText(`${tempLat.toFixed(4)}, ${tempLon.toFixed(4)}`);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <div className="w-full max-w-md">
      <div
        style={{
          background: 'rgba(15, 23, 42, 0.85)',
          border: '1px solid rgba(52, 211, 153, 0.3)',
          backdropFilter: 'blur(16px)',
        }}
        className="rounded-2xl p-5 shadow-2xl"
      >
        {/* Header */}
        <div className="flex items-center gap-3 mb-1">
          <div className="bg-emerald-500/20 border border-emerald-500/40 p-2 rounded-lg">
            <MapPin className="w-4 h-4 text-emerald-400" />
          </div>
          <div>
            <h2 className="text-base font-bold text-white">Location Picker</h2>
            <p className="text-xs text-emerald-400/70">India region • Click or drag on map</p>
          </div>
        </div>

        {/* Canvas */}
        <div className="rounded-xl overflow-hidden mb-4 border border-emerald-500/20">
          <canvas
            ref={canvasRef}
            width={CANVAS_W}
            height={CANVAS_H}
            onClick={handleCanvasInteract}
            onMouseDown={() => setIsDragging(true)}
            onMouseMove={handleMouseMove}
            onMouseUp={() => setIsDragging(false)}
            onMouseLeave={() => setIsDragging(false)}
            className="w-full cursor-crosshair block"
          />
        </div>

        {/* Coordinate inputs */}
        <div className="grid grid-cols-2 gap-3 mb-4">
          <div
            style={{ background: 'rgba(52, 211, 153, 0.05)', border: '1px solid rgba(52, 211, 153, 0.2)' }}
            className="rounded-lg p-3"
          >
            <label className="text-xs font-semibold text-emerald-400 uppercase tracking-wider block mb-1">
              Latitude
            </label>
            <div className="flex items-center gap-1">
              <input
                type="number"
                value={parseFloat(tempLat.toFixed(4))}
                onChange={(e) => setTempLat(clamp(parseFloat(e.target.value) || 0, BOUNDS.minLat, BOUNDS.maxLat))}
                className="text-lg font-bold text-white bg-transparent outline-none w-full"
                step="0.01"
                min={BOUNDS.minLat}
                max={BOUNDS.maxLat}
              />
              <span className="text-emerald-400 text-sm">°N</span>
            </div>
          </div>

          <div
            style={{ background: 'rgba(52, 211, 153, 0.05)', border: '1px solid rgba(52, 211, 153, 0.2)' }}
            className="rounded-lg p-3"
          >
            <label className="text-xs font-semibold text-emerald-400 uppercase tracking-wider block mb-1">
              Longitude
            </label>
            <div className="flex items-center gap-1">
              <input
                type="number"
                value={parseFloat(tempLon.toFixed(4))}
                onChange={(e) => setTempLon(clamp(parseFloat(e.target.value) || 0, BOUNDS.minLon, BOUNDS.maxLon))}
                className="text-lg font-bold text-white bg-transparent outline-none w-full"
                step="0.01"
                min={BOUNDS.minLon}
                max={BOUNDS.maxLon}
              />
              <span className="text-emerald-400 text-sm">°E</span>
            </div>
          </div>
        </div>

        {/* Buttons */}
        <div className="flex gap-2">
          <button
            onClick={handleReset}
            className="flex items-center gap-1 px-3 py-2 rounded-lg text-sm font-medium text-gray-400 hover:text-white transition-colors"
            style={{ background: 'rgba(255,255,255,0.05)', border: '1px solid rgba(255,255,255,0.1)' }}
          >
            <RotateCcw className="w-3.5 h-3.5" />
            Reset
          </button>

          <button
            onClick={handleApply}
            className="flex-1 flex items-center justify-center gap-2 py-2 rounded-lg text-sm font-bold text-slate-900 bg-emerald-400 hover:bg-emerald-300 transition-colors shadow-lg"
          >
            <CornerDownLeft className="w-4 h-4" />
            Get Forecast
          </button>

          <button
            onClick={handleCopy}
            className="flex items-center gap-1 px-3 py-2 rounded-lg text-sm font-medium transition-colors"
            style={{
              background: copied ? 'rgba(52,211,153,0.15)' : 'rgba(255,255,255,0.05)',
              border: `1px solid ${copied ? 'rgba(52,211,153,0.4)' : 'rgba(255,255,255,0.1)'}`,
              color: copied ? '#34d399' : '#9ca3af',
            }}
          >
            {copied ? <Check className="w-3.5 h-3.5" /> : <Copy className="w-3.5 h-3.5" />}
            {copied ? 'Copied' : 'Copy'}
          </button>
        </div>
      </div>
    </div>
  );
}