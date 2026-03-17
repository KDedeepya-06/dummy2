import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
import joblib
import os

# Create directories if they don't exist
os.makedirs('backend/models', exist_ok=True)


def train_agriculture_model():

    np.random.seed(42)
    n_samples = 5000

    locations = np.random.randint(0, 7, n_samples)

    data = {
        'location': locations,
        'crop_type': np.random.randint(0, 5, n_samples),
        'soil_type': np.random.randint(0, 3, n_samples),
        'soil_moisture': np.random.uniform(10, 80, n_samples),
        'temperature': np.random.uniform(20, 40, n_samples),
        'rainfall': np.random.uniform(0, 30, n_samples),
        'humidity': np.random.uniform(40, 90, n_samples),
        'wind_speed': np.random.uniform(2, 15, n_samples),
        'field_area': np.random.uniform(1, 10, n_samples),
        'irrigation_method': np.random.randint(0, 3, n_samples)
    }

    df = pd.DataFrame(data)

    df['water_requirement'] = (
        df['field_area'] * 1000
        + df['crop_type'] * 200
        - df['rainfall'] * 40
        + df['temperature'] * 50
        - df['soil_moisture'] * 20
        + df['humidity'] * 10
    )

    df['water_requirement'] = df['water_requirement'].clip(lower=500)

    X = df[['location', 'crop_type', 'soil_type', 'soil_moisture',
            'temperature', 'rainfall', 'humidity', 'wind_speed',
            'field_area', 'irrigation_method']]

    y = df['water_requirement']

    model = RandomForestRegressor(n_estimators=100, random_state=42)
    model.fit(X, y)

    joblib.dump(model, 'backend/models/agriculture_model.pkl')

    print("Agriculture model trained and saved.")


def train_industry_model():

    np.random.seed(42)
    n_samples = 1000

    data = {
        'industrial_zone': np.random.randint(0, 3, n_samples),
        'production_units': np.random.uniform(100, 5000, n_samples),
        'water_per_unit': np.random.uniform(5, 50, n_samples),
        'recycled_water': np.random.uniform(0, 1000, n_samples)
    }

    df = pd.DataFrame(data)

    df['water_usage'] = (
        df['production_units'] * df['water_per_unit']
        - df['recycled_water']
    )

    df['water_usage'] = df['water_usage'].clip(lower=100)

    X = df[['industrial_zone', 'production_units',
            'water_per_unit', 'recycled_water']]

    y = df['water_usage']

    model = LinearRegression()
    model.fit(X, y)

    joblib.dump(model, 'backend/models/industry_model.pkl')

    print("Industry model trained and saved.")


def train_municipal_model():

    np.random.seed(42)
    n_samples = 1000

    data = {
        'population': np.random.uniform(10000, 500000, n_samples),
        'rainfall': np.random.uniform(0, 200, n_samples),
        'reservoir_levels': np.random.uniform(10, 100, n_samples)
    }

    df = pd.DataFrame(data)

    df['water_demand'] = (
        df['population'] * 150
        - df['rainfall'] * 1000
        - df['reservoir_levels'] * 500
    )

    df['water_demand'] = df['water_demand'].clip(lower=10000)

    X = df[['population', 'rainfall', 'reservoir_levels']]
    y = df['water_demand']

    model = RandomForestRegressor(n_estimators=100, random_state=42)
    model.fit(X, y)

    joblib.dump(model, 'backend/models/municipal_model.pkl')

    print("Municipal model trained and saved.")


if __name__ == "__main__":

    train_agriculture_model()
    train_industry_model()
    train_municipal_model()