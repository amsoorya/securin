from fastapi import FastAPI, Query
from fastapi.responses import JSONResponse
import pandas as pd

app = FastAPI(title="Delhi Weather Forecast API")

# Load and preprocess dataset
DATA_PATH = r"C:\Users\JAYA SOORYA\OneDrive\Documents\securin\fully_cleaned_weather_data.csv"
df = pd.read_csv(DATA_PATH)

# Ensure datetime parsing
df['datetime_utc'] = pd.to_datetime(df['datetime_utc'], errors='coerce', format='%Y%m%d-%H:%M')

@app.get("/")
def root():
    return {"message": "Delhi Weather Forecast API is running"}

# 1️⃣ Get weather details for a specific date or month
@app.get("/weather/")
def get_weather_details(
    year: int = Query(..., description="Year, e.g. 2005"),
    month: int = Query(None, description="Month (1-12), optional"),
    day: int = Query(None, description="Day (1-31), optional")
):
    filtered = df[df['datetime_utc'].dt.year == year]
    if month:
        filtered = filtered[filtered['datetime_utc'].dt.month == month]
    if day:
        filtered = filtered[filtered['datetime_utc'].dt.day == day]

    if filtered.empty:
        return JSONResponse({"message": "No data found for the given date/month/year"}, status_code=404)

    data = filtered[['_conds', '_tempm', '_hum', '_pressurem']].to_dict(orient="records")
    return data

# 2️⃣ Get high, median, and minimum temperatures for each month of a given year
@app.get("/temperature_summary/")
def temperature_summary(year: int = Query(..., description="Year, e.g. 2010")):
    filtered = df[df['datetime_utc'].dt.year == year]

    if filtered.empty:
        return JSONResponse({"message": "No data found for the given year"}, status_code=404)

    summary = (
        filtered.groupby(filtered['datetime_utc'].dt.month)['_tempm']
        .agg(['max', 'median', 'min'])
        .reset_index()
        .rename(columns={'datetime_utc': 'month'})
    )

    return summary.to_dict(orient="records")
