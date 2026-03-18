import pandas as pd
import numpy as np
import pywt
import joblib
import matplotlib.pyplot as plt
import tensorflow as tf
from math import atan2, degrees
from datetime import timedelta


def prepare_temperature_data(accum_path="combined_accum_temp.csv", inst_path="combined_instant_temp.csv"):
    df_accum = pd.read_csv(accum_path)
    df_inst = pd.read_csv(inst_path)

    # Convert time
    df_accum['valid_time'] = pd.to_datetime(df_accum['valid_time'])
    df_inst['valid_time'] = pd.to_datetime(df_inst['valid_time'])

    # Merge both datasets
    df = pd.merge(df_accum, df_inst, on=['valid_time', 'latitude', 'longitude'], how='inner')

    # -------------------- Feature Engineering --------------------
    df['t2m_c'] = df['t2m'] - 273.15
    df['d2m_c'] = df['d2m'] - 273.15
    df['rh'] = 100 * (np.exp((17.625 * df['d2m_c']) / (243.04 + df['d2m_c'])) /
                      np.exp((17.625 * df['t2m_c']) / (243.04 + df['t2m_c'])))
    df['wind_speed'] = np.sqrt(df['u10']**2 + df['v10']**2)
    df['wind_dir'] = df.apply(lambda r: degrees(atan2(r['v10'], r['u10'])), axis=1)

    # Temporal features
    df['month'] = df['valid_time'].dt.month
    df['day'] = df['valid_time'].dt.day
    df['hour'] = df['valid_time'].dt.hour

    # Lag features
    df['t2m_lag1'] = df['t2m'].shift(1).fillna(method='bfill')
    df['t2m_lag3'] = df['t2m'].shift(3).fillna(method='bfill')
    df['t2m_rolling3'] = df['t2m'].rolling(3).mean().fillna(method='bfill')

    print("✅ Data merged and prepared successfully!")
    print(f"Shape: {df.shape}")

    return df


def predict_next_7days(df, model_path='temp_best_model.h5',
                       feature_scaler_path='feature_scaler_temp.pkl',
                       target_scaler_path='target_scaler_temp.pkl'):

    # -------------------- Load Model and Scalers --------------------
    model = tf.keras.models.load_model(model_path, compile=False)
    feature_scaler = joblib.load(feature_scaler_path)
    target_scaler = joblib.load(target_scaler_path)

    # -------------------- Helper Functions --------------------
    def apply_wavelet(series):
        approx, _ = pywt.dwt(series, 'db1')
        return np.interp(np.arange(len(series)), np.linspace(0, len(series)-1, len(approx)), approx)

    def create_sequences(X, seq_len):
        return np.array([X[-seq_len:]], dtype=np.float32)

    # -------------------- Feature Preparation --------------------
    features = [
        'latitude','longitude','u10','v10','d2m','sp','tcc','slt',
        'rh','wind_speed','wind_dir','month','day','hour',
        't2m_lag1','t2m_lag3','t2m_rolling3'
    ]

    # Apply wavelet smoothing (same as training)
    smooth_feats = ['d2m','sp','tcc','slt','rh','wind_speed']
    for col in smooth_feats:
        df[col] = apply_wavelet(df[col].values)

    X = feature_scaler.transform(df[features])
    seq_len = 72
    seq = create_sequences(X, seq_len)

    # -------------------- Predict Next 7 Days (168 hours) --------------------
    preds = []
    last_timestamp = df['valid_time'].iloc[-1]

    for i in range(7 * 24):
        next_pred_scaled = model.predict(seq, verbose=0)
        next_pred = target_scaler.inverse_transform(next_pred_scaled)[0][0]
        preds.append(next_pred - 273.15)  # Kelvin → °C

        # Roll sequence forward
        next_features = seq[0, -1, :].copy()
        seq = np.append(seq[:, 1:, :], [[next_features]], axis=1)

    # -------------------- Plot and Output --------------------
    future_dates = [last_timestamp + timedelta(hours=i+1) for i in range(len(preds))]

    plt.figure(figsize=(10, 5))
    plt.plot(future_dates, preds, color='blue', label='Predicted Temp (°C)')
    plt.legend()
    plt.title("Next 7 Days Temperature Forecast")
    plt.xlabel("Date")
    plt.ylabel("Temperature (°C)")
    plt.grid(True)
    plt.show()

    return {
        "predictions": preds,
        "dates": future_dates
    }


# -------------------- Usage Example --------------------
if __name__ == "__main__":
    df = prepare_temperature_data("csv/combined_accum_temp.csv", "csv/combined_instant_temp.csv")
    results = predict_next_7days(df)
