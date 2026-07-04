# Germany Renewables Grafana Dashboard

A local data analytics project that collects German electricity generation and day-ahead electricity price data, stores it in PostgreSQL, and visualizes it in Grafana dashboards.

The project uses Python to load data from the Energy-Charts API, PostgreSQL as the database, Docker Compose to run the services locally, and Grafana for dashboard visualizations.

## Project overview

This project analyzes renewable electricity generation and day-ahead electricity prices in Germany.

It includes:

- Electricity generation by source
- Renewable generation by type
- Renewable share of total generation
- Average renewable share
- Day-ahead electricity prices
- Average, minimum, and negative price hours
- Price vs renewable share comparison

## Tech stack

- Python
- PostgreSQL
- Grafana
- Docker Compose
- Energy-Charts API
- SQL

## Architecture

```text
Energy-Charts API
→ Python data loader scripts
→ PostgreSQL database
→ Grafana dashboards
```

## Project structure

```text
germany-renewables-grafana/
  docker-compose.yml
  README.md
  .gitignore
  app/
    load_energy_charts.py
    load_energy_prices.py
    requirements.txt
  docs/
    screenshots/
      renewables-overview-dashboard.png
      day-ahead-prices-dashboard.png
```

## Data source

The project uses data from the Energy-Charts API.

Generation data is loaded from the public power endpoint.

Price data is loaded from the day-ahead electricity price endpoint for the Germany/Luxembourg bidding zone.

## Running the project

Start the Docker containers:

```bash
docker compose up -d
```

This starts:

- PostgreSQL on port `5432`
- Grafana on port `3000`

Open Grafana in the browser:

```text
http://localhost:3000
```

## Python setup

Go into the app folder:

```bash
cd app
```

Create a virtual environment:

```bash
python3 -m venv .venv
```

Activate it:

```bash
source .venv/bin/activate
```

Install the required Python packages:

```bash
pip install -r requirements.txt
```

Run the generation data loader:

```bash
python load_energy_charts.py
```

Run the price data loader:

```bash
python load_energy_prices.py
```

## Database tables

The Python scripts create and update two PostgreSQL tables.

### `electricity_generation`

Stores electricity generation by technology.

Columns include:

- `timestamp_utc`
- `technology`
- `value_mw`

### `day_ahead_prices`

Stores day-ahead electricity prices.

Columns include:

- `timestamp_utc`
- `bidding_zone`
- `price_eur_per_mwh`

## Grafana setup

After starting the Docker containers, open Grafana at:

```text
http://localhost:3000
```

Default login:

- Username: `admin`
- Password: `admin`

Add PostgreSQL as a Grafana data source:

- Host: `postgres:5432`
- Database: `energy`
- User: `energy_user`
- Password: `energy_pass`
- TLS/SSL: disabled

The dashboards were created manually in Grafana using SQL queries against the PostgreSQL tables:

- `electricity_generation`
- `day_ahead_prices`

Main dashboard panels include:

- Electricity generation by source
- Renewable generation by type
- Renewable share over time
- Average renewable share
- Day-ahead price over time
- Average price
- Minimum price
- Negative price hours
- Price vs renewable share

> Note: The current version does not automatically provision Grafana dashboards. After running the project, dashboards can be recreated manually in Grafana using the database tables above.

## Dashboards

### Germany Renewables Overview

![Germany Renewables Overview](docs/screenshots/renewables-overview-dashboard.png)

### Germany Day-Ahead Electricity Prices

![Germany Day-Ahead Electricity Prices](docs/screenshots/price-vs-renewable-share.png)

## Useful Docker commands

Start the containers:

```bash
docker compose up -d
```

Stop the containers but keep saved data:

```bash
docker compose down
```

Check running containers:

```bash
docker compose ps
```

View Grafana logs:

```bash
docker logs energy_grafana
```

View PostgreSQL logs:

```bash
docker logs energy_postgres
```

## Notes

Docker volumes are used to persist PostgreSQL and Grafana data.

This means database data and Grafana settings are kept even if the containers are stopped.

Avoid running this command unless you want to delete saved data:

```bash
docker compose down -v
```

## Future improvements

Possible future improvements include:

- Add automatic Grafana dashboard provisioning
- Add dynamic date ranges in the Python loader scripts
- Schedule the Python scripts to update data automatically
- Add ENTSO-E API data for wider European electricity market analysis
- Add more countries and bidding zones
- Add exported Grafana dashboard JSON files
- Add TimescaleDB for time-series optimization

## Key concepts used

This project demonstrates:

- API data ingestion with Python
- PostgreSQL table creation and inserts
- SQL-based analytics
- Docker Compose service orchestration
- Grafana dashboard creation
- Renewable energy data analysis
- Local data engineering workflow