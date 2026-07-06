"""CityPulse AI configuration: dataset catalog and app constants."""

import os

MODEL_NAME = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
MAX_BYTES_BILLED = int(os.getenv("MAX_BYTES_BILLED", 3 * 10**9))  # 3 GB safety cap
GCP_PROJECT = os.getenv("GOOGLE_CLOUD_PROJECT", "ai-for-better-living-501605")

# Public BigQuery datasets the assistant is allowed to query.
DATASET_CATALOG = {
    "austin_311": {
        "table": "bigquery-public-data.austin_311.311_service_requests",
        "description": "Austin 311 citizen service requests (complaints, city services).",
        "schema": (
            "unique_key STRING, complaint_description STRING, source STRING, "
            "status STRING, created_date TIMESTAMP, close_date TIMESTAMP, "
            "incident_zip STRING, city STRING, county STRING, "
            "latitude FLOAT64, longitude FLOAT64"
        ),
        "domain": "Citizen engagement & public services",
    },
    "chicago_crime": {
        "table": "bigquery-public-data.chicago_crime.crime",
        "description": "Chicago crime reports since 2001 (type, location, arrests).",
        "schema": (
            "unique_key INT64, date TIMESTAMP, primary_type STRING, "
            "description STRING, location_description STRING, arrest BOOL, "
            "district INT64, year INT64, latitude FLOAT64, longitude FLOAT64"
        ),
        "domain": "Public safety & emergency preparedness",
    },
    "global_air_quality": {
        "table": "bigquery-public-data.openaq.global_air_quality",
        "description": "Global OpenAQ air-quality sensor readings (PM2.5, PM10, NO2...).",
        "schema": (
            "location STRING, city STRING, country STRING, pollutant STRING, "
            "value FLOAT64, timestamp TIMESTAMP, unit STRING, "
            "latitude FLOAT64, longitude FLOAT64"
        ),
        "domain": "Environmental sustainability & climate resilience",
    },
    "london_bicycles": {
        "table": "bigquery-public-data.london_bicycles.cycle_hire",
        "description": "London public bike-share rentals (duration, stations, time).",
        "schema": (
            "rental_id INT64, duration INT64, start_date TIMESTAMP, "
            "end_date TIMESTAMP, start_station_name STRING, end_station_name STRING"
        ),
        "domain": "Urban mobility & transportation",
    },
}

SAMPLE_QUESTIONS = [
    "What are the top 10 complaint types in Austin 311 requests?",
    "Show the monthly trend of crimes in Chicago for 2023.",
    "Which 10 cities have the worst average PM2.5 air quality?",
    "What are the busiest bike-share start stations in London?",
    "How many Chicago crimes led to an arrest, by year since 2018?",
]
