import React, { useEffect, useState } from 'react';
import { Sun, Leaf, Thermometer, TrendingUp, TrendingDown, AlertCircle, Loader2 } from 'lucide-react';
import { getForecast } from '../assets/apiConsumer';

function MarkdownRenderer({ text = '' }) {
  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '4px' }}>
      {text.split('\n').map((line, i) => {
        const t = line.trim();
        if (!t) return <div key={i} style={{ height: '8px' }} />;

        if (t.startsWith('### '))
          return (
            <h3 key={i} style={{ color: '#6ee7b7', fontWeight: 700, fontSize: '16px', margin: '16px 0 4px' }}>
              {t.slice(4)}
            </h3>
          );
        if (t.startsWith('#### '))
          return (
            <h4 key={i} style={{ color: '#34d399', fontWeight: 600, fontSize: '14px', margin: '12px 0 4px' }}>
              {t.slice(5)}
            </h4>
          );

        const parts = t.split(/(\*\*.*?\*\*|\*.*?\*)/g).map((p, idx) => {
          if (p.startsWith('**') && p.endsWith('**'))
            return <strong key={idx} style={{ color: '#ffffff', fontWeight: 600 }}>{p.slice(2, -2)}</strong>;
          if (p.startsWith('*') && p.endsWith('*'))
            return <em key={idx} style={{ color: '#d1d5db', fontStyle: 'italic' }}>{p.slice(1, -1)}</em>;
          return p;
        });

        const isWarning = t.startsWith('⚠');
        const isBullet = t.startsWith('•') || t.startsWith('-') || t.startsWith('*');
        const isNumbered = /^\d+\./.test(t);

        if (isWarning)
          return (
            <p key={i} style={{ color: '#fcd34d', fontSize: '14px', display: 'flex', gap: '8px', alignItems: 'flex-start', margin: 0 }}>
              <AlertCircle style={{ width: 16, height: 16, marginTop: 2, flexShrink: 0 }} />
              <span>{parts}</span>
            </p>
          );

        if (isBullet || isNumbered)
          return (
            <p key={i} style={{ color: '#d1d5db', fontSize: '14px', paddingLeft: '12px', display: 'flex', gap: '8px', margin: 0 }}>
              <span style={{ color: '#34d399', flexShrink: 0 }}>›</span>
              <span>{parts}</span>
            </p>
          );

        return (
          <p key={i} style={{ color: '#d1d5db', fontSize: '14px', lineHeight: 1.6, margin: 0 }}>
            {parts}
          </p>
        );
      })}
    </div>
  );
}

const safe = (num, d = 1) => (typeof num === 'number' ? num.toFixed(d) : '–');

function groupByDay(dates, temps) {
  const map = {};
  dates.forEach((dateStr, i) => {
    // Force local date parsing by replacing T separator
    const d = new Date(dateStr.replace('T', ' '));
    const key = d.toLocaleDateString('en-US', {
      weekday: 'short',
      month: 'short',
      day: 'numeric',
    });
    if (!map[key]) map[key] = [];
    map[key].push({ date: dateStr, temp: temps[i] });
  });
  return Object.entries(map);
}

function StatCard({ label, value, unit, icon: Icon, color }) {
  return (
    <div
      style={{
        background: 'rgba(255,255,255,0.06)',
        border: '1px solid rgba(255,255,255,0.1)',
        borderRadius: '16px',
        padding: '20px',
        display: 'flex',
        flexDirection: 'column',
        gap: '8px',
      }}
    >
      <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
        <Icon style={{ width: 16, height: 16, color }} />
        <span style={{ fontSize: '11px', textTransform: 'uppercase', letterSpacing: '0.1em', color: '#6b7280' }}>
          {label}
        </span>
      </div>
      <div style={{ display: 'flex', alignItems: 'flex-end', gap: '4px' }}>
        <span style={{ fontSize: '36px', fontWeight: 700, color, lineHeight: 1 }}>{value}</span>
        <span style={{ color: '#9ca3af', fontSize: '14px', marginBottom: '2px' }}>{unit}</span>
      </div>
    </div>
  );
}

export function ForecastPage({ lat, lon }) {
  const [forecast, setForecast] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [selectedDay, setSelectedDay] = useState(0);

  useEffect(() => {
    setLoading(true);
    setError(null);
    setForecast(null);
    getForecast(lat, lon)
      .then((res) => {
        setForecast(res.data);
        setSelectedDay(0);
        setLoading(false);
      })
      .catch(() => {
        setError('Failed to fetch forecast. Is the backend running?');
        setLoading(false);
      });
  }, [lat, lon]);

  if (loading)
    return (
      <div style={{ width: '100%', minHeight: '60vh', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap: '16px' }}>
        <Loader2 style={{ width: 40, height: 40, color: '#34d399', animation: 'spin 1s linear infinite' }} />
        <p style={{ color: '#6b7280', fontSize: '13px', letterSpacing: '0.2em', textTransform: 'uppercase' }}>Fetching forecast…</p>
        <style>{`@keyframes spin { from { transform: rotate(0deg); } to { transform: rotate(360deg); } }`}</style>
      </div>
    );

  if (error)
    return (
      <div style={{ width: '100%', minHeight: '40vh', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
        <div style={{ background: 'rgba(239,68,68,0.1)', border: '1px solid rgba(239,68,68,0.3)', borderRadius: '16px', padding: '32px', display: 'flex', alignItems: 'center', gap: '16px', maxWidth: '400px' }}>
          <AlertCircle style={{ width: 32, height: 32, color: '#f87171', flexShrink: 0 }} />
          <p style={{ color: '#fca5a5', margin: 0 }}>{error}</p>
        </div>
      </div>
    );

  if (!forecast) return null;

  const daysList = groupByDay(forecast.dates || [], forecast.temperatures || []);
  if (!daysList.length) return null;

  const currentDay = daysList[selectedDay];
  const hours = currentDay[1];
  const temps = hours.map((h) => h.temp ?? 0);
  const avgTemp = temps.reduce((s, t) => s + t, 0) / temps.length;
  const minTemp = Math.min(...temps);
  const maxTemp = Math.max(...temps);

  return (
    <div style={{ width: '100%', padding: '0 24px 80px' }}>
      <div style={{ maxWidth: '960px', margin: '0 auto', display: 'flex', flexDirection: 'column', gap: '24px' }}>

        {/* Header */}
        <div>
          <p style={{ fontSize: '11px', textTransform: 'uppercase', letterSpacing: '0.3em', color: 'rgba(52,211,153,0.7)', marginBottom: '4px' }}>
            7-Day Outlook
          </p>
          <h2 style={{ fontSize: '30px', fontWeight: 700, color: '#ffffff', margin: '0 0 4px' }}>
            Temperature Forecast
          </h2>
          <p style={{ color: '#6b7280', fontSize: '13px', margin: 0 }}>
            Lat {lat.toFixed(4)}°N · Lon {lon.toFixed(4)}°E
          </p>
        </div>

        {/* Day selector */}
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(100px, 1fr))', gap: '8px' }}>
          {daysList.map((day, idx) => {
            const midTemp = day[1][Math.floor(day[1].length / 2)]?.temp ?? 0;
            const isSelected = selectedDay === idx;
            return (
              <button
                key={idx}
                onClick={() => setSelectedDay(idx)}
                style={{
                  background: isSelected ? 'rgba(52,211,153,0.15)' : 'rgba(255,255,255,0.04)',
                  border: isSelected ? '1px solid rgba(52,211,153,0.5)' : '1px solid rgba(255,255,255,0.07)',
                  borderRadius: '12px',
                  padding: '12px 8px',
                  textAlign: 'center',
                  cursor: 'pointer',
                  transition: 'all 0.15s',
                }}
              >
                <p style={{ fontSize: '11px', fontWeight: 700, textTransform: 'uppercase', letterSpacing: '0.05em', color: isSelected ? '#6ee7b7' : '#9ca3af', margin: '0 0 2px' }}>
                  {day[0].split(',')[0]}
                </p>
                <p style={{ fontSize: '11px', color: isSelected ? 'rgba(52,211,153,0.7)' : '#4b5563', margin: '0 0 4px' }}>
                  {day[0].split(',')[1]?.trim()}
                </p>
                {/* ← THE FIX: explicit color and font-size so it can't be invisible */}
                <p style={{ fontSize: '20px', fontWeight: 700, color: isSelected ? '#ffffff' : '#e5e7eb', margin: 0 }}>
                  {safe(midTemp, 0)}°
                </p>
              </button>
            );
          })}
        </div>

        {/* Stats */}
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '12px' }}>
          <StatCard label="Average" value={safe(avgTemp)} unit="°C" icon={Thermometer} color="#34d399" />
          <StatCard label="Minimum" value={safe(minTemp)} unit="°C" icon={TrendingDown} color="#60a5fa" />
          <StatCard label="Maximum" value={safe(maxTemp)} unit="°C" icon={TrendingUp} color="#fb923c" />
        </div>

        {/* Hourly scroll */}
        <div
          style={{
            background: 'rgba(255,255,255,0.03)',
            border: '1px solid rgba(255,255,255,0.07)',
            borderRadius: '16px',
            padding: '20px',
          }}
        >
          <p style={{ fontSize: '11px', textTransform: 'uppercase', letterSpacing: '0.1em', color: '#6b7280', marginBottom: '16px' }}>
            Hourly Temperature — {currentDay[0]}
          </p>
          <div style={{ display: 'flex', gap: '8px', overflowX: 'auto', paddingBottom: '8px' }}>
            {hours.map((h, idx) => {
              const hour = new Date(h.date.replace('T', ' ')).getHours();
              const isDay = hour >= 6 && hour < 19;
              return (
                <div key={idx} style={{ flexShrink: 0, textAlign: 'center', minWidth: '60px' }}>
                  <p style={{ fontSize: '11px', color: '#6b7280', marginBottom: '6px', fontFamily: 'monospace' }}>
                    {String(hour).padStart(2, '0')}:00
                  </p>
                  <div
                    style={{
                      background: isDay ? 'rgba(251,191,36,0.12)' : 'rgba(96,165,250,0.1)',
                      border: isDay ? '1px solid rgba(251,191,36,0.25)' : '1px solid rgba(96,165,250,0.2)',
                      borderRadius: '10px',
                      padding: '8px 4px',
                    }}
                  >
                    {/* ← THE FIX: hardcoded color string, not a Tailwind class */}
                    <p style={{ fontSize: '13px', fontWeight: 700, color: isDay ? '#fbbf24' : '#93c5fd', margin: 0, whiteSpace: 'nowrap' }}>
                      {safe(h.temp, 1)}°
                    </p>
                  </div>
                </div>
              );
            })}
          </div>
        </div>

        {/* AI Recommendations */}
        <div
          style={{
            background: 'rgba(255,255,255,0.03)',
            border: '1px solid rgba(52,211,153,0.15)',
            borderRadius: '16px',
            padding: '24px',
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center', gap: '12px', marginBottom: '20px' }}>
            <div style={{ background: 'rgba(52,211,153,0.15)', border: '1px solid rgba(52,211,153,0.3)', padding: '10px', borderRadius: '12px' }}>
              <Leaf style={{ width: 20, height: 20, color: '#34d399' }} />
            </div>
            <div>
              <h3 style={{ fontSize: '18px', fontWeight: 700, color: '#ffffff', margin: 0 }}>Farm Recommendations</h3>
              <p style={{ fontSize: '12px', color: 'rgba(52,211,153,0.6)', margin: 0 }}>Powered by Gemini AI</p>
            </div>
          </div>
          <div
            style={{
              background: 'rgba(0,0,0,0.2)',
              border: '1px solid rgba(255,255,255,0.05)',
              borderRadius: '12px',
              padding: '20px',
            }}
          >
            <MarkdownRenderer text={forecast.recommendations} />
          </div>
        </div>

      </div>
    </div>
  );
}