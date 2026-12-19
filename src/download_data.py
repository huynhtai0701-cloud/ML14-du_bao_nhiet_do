import requests
import pandas as pd

url = "https://archive-api.open-meteo.com/v1/archive"
params = {
    "latitude": 12.2388,
    "longitude": 109.1967,
    "start_date": "2021-01-01",
    "end_date": "2025-12-31",
    "daily": "temperature_2m_mean,relative_humidity_2m_mean,precipitation_sum",
    "timezone": "Asia/Bangkok",
}
resp = requests.get(url, params=params, timeout=60)
data = resp.json()
if "daily" not in data:
    print("Loi tu API:", data)
    raise SystemExit(1)

df = pd.DataFrame(data["daily"]).rename(columns={"time": "date"})
df.to_csv("data/nhatrang_weather.csv", index=False)
print(df.shape)
print(df.head())
print(df.isna().sum())