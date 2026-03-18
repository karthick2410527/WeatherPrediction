import requests
import pandas as pd
import numpy as np
from datetime import date, timedelta
from utils.get_soil_type import get_soil_type

pd.set_option('display.max_columns', None)


def fetch_and_prepare_data(latitude, longitude):
    end_date = date.today() - timedelta(days=1)
    start_date = end_date - timedelta(days=18)

    # 1. API call
    api_url = (
        f"https://archive-api.open-meteo.com/v1/archive?latitude={latitude}&longitude={longitude}"
        f"&start_date={start_date}&end_date={end_date}"
        "&hourly=temperature_2m,relative_humidity_2m,dew_point_2m,surface_pressure,"
        "cloud_cover,wind_speed_10m,wind_direction_10m,precipitation"
    )
    response = requests.get(api_url)
    response.raise_for_status()
    data = response.json()
    print(data)

    # 2. Load into DataFrame
    df = pd.DataFrame(data['hourly'])
    df['time'] = pd.to_datetime(df['time'])

    # 3. Filter for specific hours
    specific_hours = [0, 6, 12, 18]
    df = df[df['time'].dt.hour.isin(specific_hours)].copy()

    # 4. Add soil type — convert "No data" strings to 0.0
    soil_type = get_soil_type(longitude, latitude)
    df['slt'] = soil_type
    df['slt'] = pd.to_numeric(df['slt'], errors='coerce').fillna(0).astype(float)
    print(df['slt'])

    # 5. Rename columns
    df = df.rename(columns={
        'time': 'valid_time',
        'temperature_2m': 't2m',
        'relative_humidity_2m': 'rh',
        'dew_point_2m': 'd2m',
        'surface_pressure': 'sp',
        'cloud_cover': 'tcc',
        'wind_speed_10m': 'wind_speed',
        'wind_direction_10m': 'wind_dir'
    })

    # 6. Unit conversions
    df['t2m'] = df['t2m'] + 273.15
    df['d2m'] = df['d2m'] + 273.15
    df['sp'] = df['sp'] * 100
    df['tcc'] = df['tcc'] / 100

    # 7. Calculate u10 and v10
    wind_dir_rad = np.deg2rad(df['wind_dir'])
    df['u10'] = -df['wind_speed'] * np.sin(wind_dir_rad)
    df['v10'] = -df['wind_speed'] * np.cos(wind_dir_rad)
    df['wind_dir'] = df['wind_dir'].apply(lambda x: x - 360 if x > 180 else x)

    # 8. Time-based features
    df['month'] = df['valid_time'].dt.month
    df['day'] = df['valid_time'].dt.day
    df['hour'] = df['valid_time'].dt.hour

    # 9. Lag and rolling features — fixed for pandas 2.x (bfill() replaces fillna(method='bfill'))
    df['t2m_lag1'] = df['t2m'].shift(1).bfill()
    df['t2m_lag3'] = df['t2m'].shift(3).bfill()
    df['t2m_rolling3'] = df['t2m'].rolling(3, min_periods=1).mean().bfill()

    # 10. Location columns
    df['latitude'] = latitude
    df['longitude'] = longitude

    # 11. Final feature list
    final_features_and_target = [
        'latitude', 'longitude', 'u10', 'v10', 'd2m', 'sp', 'tcc', 'slt',
        'rh', 'wind_speed', 'wind_dir', 'month', 'day', 'hour',
        't2m_lag1', 't2m_lag3', 't2m_rolling3', 't2m', 'valid_time'
    ]

    # 12. Select last 72 rows
    final_sequence = df[final_features_and_target].tail(72)
    return final_sequence