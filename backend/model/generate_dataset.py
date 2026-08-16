import numpy as np
import pandas as pd

np.random.seed(42)

N = 5000

# ============================================================
# CLASS 0 — WATER NOT NEEDED
# ============================================================

ridge_0 = np.random.normal(60, 10, N)
valley_0 = np.random.normal(62, 10, N)

temp_0 = np.random.normal(28, 6, N)
humidity_0 = np.random.normal(68, 15, N)
rain_0 = np.random.binomial(1, 0.35, N)


# ============================================================
# CLASS 1 — WATER NEEDED
# ============================================================

ridge_1 = np.random.normal(35, 10, N)
valley_1 = np.random.normal(40, 10, N)

temp_1 = np.random.normal(34, 6, N)
humidity_1 = np.random.normal(42, 15, N)
rain_1 = np.random.binomial(1, 0.08, N)


# ============================================================
# COMBINE
# ============================================================

data_0 = pd.DataFrame({
    "soil_moisture_ridge": ridge_0,
    "soil_moisture_valley": valley_0,
    "temp": temp_0,
    "humidity": humidity_0,
    "rain": rain_0,
    "water_needed": 0
})

data_1 = pd.DataFrame({
    "soil_moisture_ridge": ridge_1,
    "soil_moisture_valley": valley_1,
    "temp": temp_1,
    "humidity": humidity_1,
    "rain": rain_1,
    "water_needed": 1
})


data = pd.concat(
    [data_0, data_1],
    ignore_index=True
)


# ============================================================
# LIMIT SENSOR VALUES TO REALISTIC RANGES
# ============================================================

data["soil_moisture_ridge"] = (
    data["soil_moisture_ridge"]
    .clip(0, 100)
    .round()
    .astype(int)
)

data["soil_moisture_valley"] = (
    data["soil_moisture_valley"]
    .clip(0, 100)
    .round()
    .astype(int)
)

data["temp"] = (
    data["temp"]
    .clip(10, 45)
    .round()
    .astype(int)
)

data["humidity"] = (
    data["humidity"]
    .clip(15, 100)
    .round()
    .astype(int)
)

data["moisture_diff"] = (
    data["soil_moisture_valley"]
    - data["soil_moisture_ridge"]
)


# ============================================================
# SHUFFLE
# ============================================================

data = data.sample(
    frac=1,
    random_state=42
).reset_index(drop=True)


# ============================================================
# SAVE
# ============================================================

data.to_csv(
    "rain_data_balanced.csv",
    index=False
)

print(data.head())

print("\nClass distribution:")
print(data["water_needed"].value_counts())

print("\nDataset shape:")
print(data.shape)