import os

# ✅ Must be set BEFORE importing TensorFlow to allow loading legacy .h5 models
os.environ["TF_USE_LEGACY_KERAS"] = "1"

from fastapi import FastAPI, Query
from pydantic import BaseModel
import uvicorn
import pandas as pd
import numpy as np
import joblib
import tensorflow as tf
from datetime import timedelta
import pywt
from utils.convert_api import fetch_and_prepare_data
from dotenv import load_dotenv
from google import genai  # ✅ Updated from deprecated google.generativeai
from fastapi.middleware.cors import CORSMiddleware

# -------------------- INIT --------------------
app = FastAPI(title="7-Day Temperature Forecast API")

# -------------------- LOAD MODEL --------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

model = tf.keras.models.load_model(
    os.path.join(BASE_DIR, "../model/temp_best_model.h5"),
    compile=False
)

feature_scaler = joblib.load(
    os.path.join(BASE_DIR, "../model/feature_scaler_temp.pkl")
)

target_scaler = joblib.load(
    os.path.join(BASE_DIR, "../model/target_scaler_temp.pkl")
)

# -------------------- ENV --------------------
load_dotenv()

# -------------------- CORS --------------------
origins = [
    "http://localhost:5173",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -------------------- GEMINI --------------------
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY not found. Please set it in .env")

# ✅ Updated Gemini client initialization
gemini_client = genai.Client(api_key=GEMINI_API_KEY)

# -------------------- HELPERS --------------------
def round_to_nearest_grid(value, step=0.25):
    return round(round(value / step) * step, 2)

def apply_wavelet(series):
    series = series.bfill().ffill()
    try:
        coeffs = pywt.wavedec(series, 'db1', level=1)
        coeffs[1:] = [np.zeros_like(c) for c in coeffs[1:]]
        return pd.Series(pywt.waverec(coeffs, 'db1')[:len(series)])
    except:
        return series

def create_sequences(X, seq_len=72):
    return np.array([X[-seq_len:]], dtype=np.float32)

# -------------------- GEMINI FUNCTION --------------------
def get_gemini_recommendations(summary: dict):
    prompt = f"""
    Based on the following 7-day weather forecast summary for India:

    Avg Temp: {summary['avg_temp_celsius']:.1f}°C
    Max Temp: {summary['max_temp_celsius']:.1f}°C
    Min Temp: {summary['min_temp_celsius']:.1f}°C

    Give:
    1. Suitable crops
    2. Irrigation advice
    3. Pest risks
    4. Warnings
    """

    try:
        # ✅ Updated Gemini API call syntax
        response = gemini_client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt
        )
        return response.text
    except Exception as e:
        return f"AI unavailable: {e}"

# -------------------- RESPONSE MODEL --------------------
class ForecastResponse(BaseModel):
    dates: list
    temperatures: list
    recommendations: str

# -------------------- API --------------------
@app.get("/forecast", response_model=ForecastResponse)
def forecast(lat: float = Query(...), lon: float = Query(...)):

    # Round coordinates
    lat = round_to_nearest_grid(lat)
    lon = round_to_nearest_grid(lon)

    # Fetch data
    df_seq = fetch_and_prepare_data(lat, lon)

    features = [
        'latitude', 'longitude', 'u10', 'v10', 'd2m', 'sp', 'tcc', 'slt',
        'rh', 'wind_speed', 'wind_dir', 'month', 'day', 'hour',
        't2m_lag1', 't2m_lag3', 't2m_rolling3'
    ]

    # Wavelet smoothing
    smooth_cols = ['d2m', 'sp', 'tcc', 'slt', 'rh', 'wind_speed']
    for col in smooth_cols:
        df_seq[col] = apply_wavelet(df_seq[col])

    # Scale
    X_seq = feature_scaler.transform(df_seq[features])
    seq = create_sequences(X_seq)

    # Predict
    preds = []
    last_time = df_seq['valid_time'].iloc[-1]

    for _ in range(7 * 24):
        pred_scaled = model.predict(seq, verbose=0)
        pred = target_scaler.inverse_transform(pred_scaled)[0][0]
        preds.append(float(pred - 273.15))

        next_features = seq[0, -1, :].copy()
        seq = np.append(seq[:, 1:, :], [[next_features]], axis=1)

    # Dates
    future_dates = [
        last_time + timedelta(hours=i + 1) for i in range(len(preds))
    ]

    # Summary
    summary = {
        "avg_temp_celsius": np.mean(preds),
        "max_temp_celsius": np.max(preds),
        "min_temp_celsius": np.min(preds),
    }

    recommendations = get_gemini_recommendations(summary)

    return ForecastResponse(
        dates=[d.isoformat() for d in future_dates],
        temperatures=preds,
        recommendations=recommendations
    )

# -------------------- RUN --------------------
if __name__ == "__main__":
    uvicorn.run("main:app", reload=True)