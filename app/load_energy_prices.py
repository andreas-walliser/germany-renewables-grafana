import requests
import psycopg2
from datetime import datetime, timezone

API_URL = "https://api.energy-charts.info/price"

PARAMS = {
    "bzn": "DE-LU",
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
            CREATE TABLE IF NOT EXISTS day_ahead_prices (
                timestamp_utc TIMESTAMPTZ PRIMARY KEY,
                bidding_zone TEXT NOT NULL,
                price_eur_per_mwh DOUBLE PRECISION
            );
        """)
    conn.commit()


def fetch_price_data():
    response = requests.get(API_URL, params=PARAMS, timeout=30)
    response.raise_for_status()
    return response.json()


def parse_price_data(data):
    """
    Energy-Charts price endpoint commonly returns:
    - unix_seconds: timestamps
    - price: price values in EUR/MWh

    This parser is defensive in case the API field names vary slightly.
    """
    timestamps = data.get("unix_seconds")
    prices = data.get("price") or data.get("prices") or data.get("data")

    if not timestamps:
        raise ValueError(f"Could not find timestamps. Available keys: {data.keys()}")

    if prices is None:
        raise ValueError(f"Could not find price values. Available keys: {data.keys()}")

    rows = []

    for ts, price in zip(timestamps, prices):
        if price is None:
            continue

        timestamp_utc = datetime.fromtimestamp(ts, tz=timezone.utc)
        rows.append((timestamp_utc, "DE-LU", float(price)))

    return rows


def insert_rows(conn, rows):
    with conn.cursor() as cur:
        cur.executemany("""
            INSERT INTO day_ahead_prices (
                timestamp_utc,
                bidding_zone,
                price_eur_per_mwh
            )
            VALUES (%s, %s, %s)
            ON CONFLICT (timestamp_utc)
            DO UPDATE SET
                bidding_zone = EXCLUDED.bidding_zone,
                price_eur_per_mwh = EXCLUDED.price_eur_per_mwh;
        """, rows)

    conn.commit()


def main():
    print("Fetching Energy-Charts price data...")
    data = fetch_price_data()

    print("Parsing price data...")
    rows = parse_price_data(data)

    print(f"Parsed {len(rows)} price rows.")

    print("Connecting to Postgres...")
    conn = psycopg2.connect(**DB_CONFIG)

    try:
        print("Creating price table if needed...")
        create_table(conn)

        print("Inserting price rows...")
        insert_rows(conn, rows)
    finally:
        conn.close()

    print("Done! Price data is now in Postgres.")


if __name__ == "__main__":
    main()