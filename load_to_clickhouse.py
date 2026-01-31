"""
Load simulated B2B SaaS data from CSVs into ClickHouse.
Run after: python simulation.py

Local mode (default user, no password):
  export CLICKHOUSE_USE_LOCAL=1
  python load_to_clickhouse.py

Remote mode (override defaults):
  CLICKHOUSE_HOST - default: 3.108.206.137
  CLICKHOUSE_PORT - default: 8123
  CLICKHOUSE_DATABASE - default: B2B SaaS
  CLICKHOUSE_USER - default: nidhi
  CLICKHOUSE_PASSWORD - set in env
"""
import os
from pathlib import Path

import numpy as np
import pandas as pd

try:
    import clickhouse_connect
except ImportError:
    raise ImportError("Install clickhouse-connect: pip install clickhouse-connect")


# Config from env
USE_LOCAL = os.environ.get("CLICKHOUSE_USE_LOCAL", "").lower() in ("1", "true", "yes")
if USE_LOCAL:
    HOST = os.environ.get("CLICKHOUSE_HOST", "localhost")
    PORT = int(os.environ.get("CLICKHOUSE_PORT", "8123"))
    DATABASE = os.environ.get("CLICKHOUSE_DATABASE", "b2b_saas")
    USER = os.environ.get("CLICKHOUSE_USER", "default")
    PASSWORD = os.environ.get("CLICKHOUSE_PASSWORD", "")
else:
    HOST = os.environ.get("CLICKHOUSE_HOST", "3.108.206.137")
    PORT = int(os.environ.get("CLICKHOUSE_PORT", "8123"))
    DATABASE = os.environ.get("CLICKHOUSE_DATABASE", "B2B SaaS")
    USER = os.environ.get("CLICKHOUSE_USER", "nidhi")
    PASSWORD = os.environ.get("CLICKHOUSE_PASSWORD", "")

# Entity CSV mapping (entity name -> csv filename)
ENTITY_FILES = {
    "market": "market.csv",
    "product": "product.csv",
    "account": "account.csv",
    "user": "user.csv",
    "subscription": "subscription.csv",
    "revenue": "revenue.csv",
    "activities_log": "activities_log.csv",
}


def pandas_to_clickhouse_type(dtype) -> str:
    """Map pandas dtype to ClickHouse type."""
    if pd.api.types.is_string_dtype(dtype) or dtype == object:
        return "String"
    if pd.api.types.is_integer_dtype(dtype):
        return "Int64"
    if pd.api.types.is_float_dtype(dtype):
        return "Float64"
    if pd.api.types.is_bool_dtype(dtype):
        return "UInt8"
    if pd.api.types.is_datetime64_any_dtype(dtype):
        return "DateTime64(3)"
    return "String"


def create_table_if_not_exists(client, table: str, df: pd.DataFrame, database: str):
    """Create ClickHouse table from DataFrame schema."""
    columns = []
    for col in df.columns:
        dtype = pandas_to_clickhouse_type(df[col].dtype)
        columns.append(f"`{col}` {dtype}")
    cols_sql = ", ".join(columns)
    db_part = f"`{database}`" if " " in database else database
    full_table = f"{db_part}.`{table}`" if database else f"`{table}`"
    client.command(
        f"CREATE TABLE IF NOT EXISTS {full_table} ({cols_sql}) ENGINE = MergeTree() ORDER BY tuple()"
    )


def load_csv(path: Path) -> pd.DataFrame | None:
    """Load CSV if it exists."""
    if not path.exists():
        return None
    df = pd.read_csv(path)
    # Fix NaN for ClickHouse: object cols -> '', else None (avoids float NaN in string context)
    for col in df.columns:
        if df[col].dtype == object or pd.api.types.is_string_dtype(df[col]):
            df[col] = df[col].fillna("").astype(str)
        else:
            df[col] = df[col].apply(lambda x: None if pd.isna(x) else x)
    return df


def main():
    base_dir = Path(__file__).parent

    # Connect
    client = clickhouse_connect.get_client(
        host=HOST,
        port=PORT,
        username=USER,
        password=PASSWORD,
    )
    # Quote database name if it contains spaces
    db_quoted = f"`{DATABASE}`" if " " in DATABASE else DATABASE
    client.command(f"CREATE DATABASE IF NOT EXISTS {db_quoted}")

    for entity, filename in ENTITY_FILES.items():
        csv_path = base_dir / filename
        df = load_csv(csv_path)
        if df is None:
            print(f"Skipping {entity}: {filename} not found (run simulation.py first)")
            continue

        table = entity
        create_table_if_not_exists(client, table, df, DATABASE)
        full_table = f"`{DATABASE}`.`{table}`" if " " in DATABASE else f"{DATABASE}.{table}"
        client.insert_df(full_table, df)
        print(f"Loaded {len(df)} rows into {full_table}")

    print("Done.")


if __name__ == "__main__":
    main()
