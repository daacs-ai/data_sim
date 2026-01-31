# B2B SaaS Data Simulation Pipeline

YAML-driven simulation of B2B SaaS entities and activities, with ClickHouse loading and dbt models.

## Setup

```bash
# Virtual environment
python3 -m venv .venv
source .venv/bin/activate  # or: source venv/bin/activate on Windows

# Dependencies
pip install -r requirements.txt
```

## Flow

### 1. Run Simulation

Generates synthetic entities (Market, Account, User, Product, Subscription, Revenue) and activities (Acquire, Activate, Use, Convert, Expand, Retain) per `entities.yaml`, `activities.yaml`, and `relationships.yaml`. All activities include timestamps.

```bash
python simulation.py
```

Output: `market.csv`, `product.csv`, `account.csv`, `user.csv`, `subscription.csv`, `revenue.csv`, `activities_log.csv`

### 2. Load into ClickHouse

```bash
python load_to_clickhouse.py
```

Environment variables (optional, defaults point to configured ClickHouse):

- `CLICKHOUSE_HOST` (default: 3.108.206.137)
- `CLICKHOUSE_PORT` (default: 8123)
- `CLICKHOUSE_DATABASE` (default: B2B SaaS)
- `CLICKHOUSE_USER` (default: nidhi)
- `CLICKHOUSE_PASSWORD` (required; set e.g. `export CLICKHOUSE_PASSWORD=nidhi`)

### 3. Run dbt

```bash
cd dbt
# Copy and configure profiles
cp profiles.yml.example ~/.dbt/profiles.yml
# Edit ~/.dbt/profiles.yml with your ClickHouse credentials

pip install dbt-core dbt-clickhouse
dbt run
dbt test
```

## Project Structure

```
├── entities.yaml       # Entity definitions (Market, Account, User, Product, Subscription, Revenue)
├── activities.yaml     # Activity definitions (Acquire, Activate, Use, Convert, Expand, Retain)
├── relationships.yaml  # Entity relationships
├── simulation.py       # YAML-driven, relationship-aware simulation
├── load_to_clickhouse.py
├── dbt/
│   ├── dbt_project.yml
│   ├── profiles.yml.example
│   └── models/
│       ├── sources.yml
│       └── marts/
│           ├── fact_*.sql
│           └── schema.yml  # Semantic models
└── requirements.txt
```

## Git

```bash
git add .
git commit -m "B2B SaaS simulation pipeline"
git push
```
