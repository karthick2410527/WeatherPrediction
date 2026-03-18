import { useState } from 'react';
import { ForecastPage } from './forecastPage/forecastPage';
import { BackgroundVideo2 } from './assets/BackgroundVid';
import { LatLonPicker } from './forecastPage/components/coordsPicker';
import './App.css';

function App() {
  // Default: Chennai, Tamil Nadu
  const [lat, setLat] = useState(13.08);
  const [lon, setLon] = useState(80.27);

  return (
    <>
      <BackgroundVideo2 />

      <div className="relative text-white w-screen flex flex-col items-center">
        {/* Hero section: title + location picker */}
        <section className="min-h-screen w-full flex items-center px-8 py-16">
          <div className="flex w-full flex-col lg:flex-row items-center justify-between gap-12">
            {/* Title block */}
            <div className="w-full lg:w-1/2 flex flex-col justify-center gap-4">
              <p className="text-xs uppercase tracking-[0.3em] text-emerald-300 font-semibold">
                AI-Powered Agricultural Intelligence
              </p>
              <h1 className="text-5xl lg:text-6xl font-bold leading-tight">
                Local Weather<br />
                <span className="text-emerald-400">Forecast</span>
              </h1>
              <p className="text-gray-300 text-lg max-w-md leading-relaxed">
                7-day temperature predictions with AI-driven crop recommendations
                for Indian farmers.
              </p>
              <div className="flex gap-4 mt-4 text-sm text-gray-400">
                <span className="flex items-center gap-1">
                  <span className="w-2 h-2 rounded-full bg-emerald-400 inline-block"></span>
                  LSTM Neural Network
                </span>
                <span className="flex items-center gap-1">
                  <span className="w-2 h-2 rounded-full bg-yellow-400 inline-block"></span>
                  Gemini AI Recommendations
                </span>
              </div>
            </div>

            {/* Location Picker */}
            <div className="w-full lg:w-1/2 flex justify-center lg:justify-end">
              <LatLonPicker lat={lat} lon={lon} setLat={setLat} setLon={setLon} />
            </div>
          </div>
        </section>

        {/* Forecast section */}
        <section className="w-full">
          <ForecastPage lat={lat} lon={lon} />
        </section>
      </div>
    </>
  );
}

export default App;