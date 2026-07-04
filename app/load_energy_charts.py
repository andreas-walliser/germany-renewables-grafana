import requests
import psycopg2
from datetime import datetime, timezone

API_URL = "https://api.energy-charts.info/public_power"

PARAMS = {
    "country": "de",
    "start": "2026-06-01",
    "end": "2026-06-08",
}

DB_CONFIG = {
    "host": "localhost",
    "port": 5432,
    "dbname": "energy",
    "user": "energy_user",
    "password": "energy_pass",
}


def create_table(conn):
    with conn.cursor() as cur:
        cur.execute("""
            CREATE TABLE IF NOT EXISTS electricity_generation (
                timestamp_utc TIMESTAMPTZ NOT NULL,
                technology TEXT NOT NULL,
                value_mw DOUBLE PRECISION,
                PRIMARY KEY (timestamp_utc, technology)
            );
        """)
    conn.commit()


def fetch_energy_charts_data():
    response = requests.get(API_URL, params=PARAMS, timeout=30)
    response.raise_for_status()
    return response.json()


def parse_public_power(data):
    timestamps = data.get("unix_seconds")

    if not timestamps:
        raise ValueError(f"Could not find timestamps. Available keys: {data.keys()}")

    series_list = data.get("production_types") or data.get("data")

    if not series_list:
        raise ValueError(f"Could not find production series. Available keys: {data.keys()}")

    rows = []

    for series in series_list:
        technology = series.get("name") or series.get("label") or series.get("type")
        values = series.get("data") or series.get("values")

        if not technology or values is None:
            continue

        for ts, value in zip(timestamps, values):
            if value is None:
                continue

            timestamp_utc = datetime.fromtimestamp(ts, tz=timezone.utc)
            rows.append((timestamp_utc, technology, float(value)))

    return rows


def insert_rows(conn, rows):
    with conn.cursor() as cur:
        cur.executemany("""
            INSERT INTO electricity_generation (
                timestamp_utc,
                technology,
                value_mw
            )
            VALUES (%s, %s, %s)
            ON CONFLICT (timestamp_utc, technology)
            DO UPDATE SET value_mw = EXCLUDED.value_mw;
        """, rows)

    conn.commit()


def main():
    print("Fetching Energy-Charts data...")
    data = fetch_energy_charts_data()

    print("Parsing data...")
    rows = parse_public_power(data)

    print(f"Parsed {len(rows)} rows.")

    print("Connecting to Postgres...")
    conn = psycopg2.connect(**DB_CONFIG)

    try:
        print("Creating table if needed...")
        create_table(conn)

        print("Inserting rows...")
        insert_rows(conn, rows)
    finally:
        conn.close()

    print("Done! Data is now in Postgres.")


if __name__ == "__main__":
    main()