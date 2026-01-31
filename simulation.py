"""
B2B SaaS Data Simulation - YAML-driven, relationship-aware.
Generates synthetic entities and activities per entities.yaml, activities.yaml, relationships.yaml.
"""
import pandas as pd
import random
import uuid
import yaml
from pathlib import Path
from faker import Faker
from datetime import datetime, timedelta

fake = Faker()

# Config
CONFIG = {
    "num_markets": 5,
    "num_products": 4,
    "num_accounts": 20,
    "num_users_per_account": (1, 5),
    "num_subscriptions_per_account": (0, 3),
    "num_revenue_per_subscription": (1, 6),
    "activities_per_entity": (1, 4),
}

# Enum values from schema
ROLES = ["admin", "editor", "viewer"]
LIFECYCLE_STAGES = ["prospect", "active", "churned"]
ACCOUNT_TYPES = ["enterprise", "mid_market", "smb"]
COMPANY_SIZES = ["1-10", "11-50", "51-200", "201-500", "500+"]
PRODUCT_CATEGORIES = ["core", "add-on"]
PLAN_TYPES = ["free", "starter", "professional", "enterprise"]
PRICING_MODELS = ["seat", "usage"]
REVENUE_TYPES = ["new", "expansion", "contraction", "churn", "reactivation"]
SUBSCRIPTION_STATUSES = ["active", "paused", "cancelled"]


def load_yaml(name: str) -> dict:
    path = Path(__file__).parent / f"{name}.yaml"
    with open(path) as f:
        return yaml.safe_load(f)


def get_fk_relationship(relationships: list, source_entity: str, via: str) -> dict | None:
    """Find relationship where source_entity has FK 'via' pointing to target."""
    for r in relationships:
        if r["source_entity"] == source_entity and via in str(r.get("via", "")):
            return r
    return None


def sample_valid_ids(df: pd.DataFrame, id_col: str, n: int = 1) -> list:
    """Sample n valid IDs from dataframe. Relationship-aware: only from existing rows."""
    ids = df[id_col].dropna().unique().tolist()
    if not ids:
        return [] if n == 1 else [[]]
    if n == 1:
        return [random.choice(ids)]
    return random.sample(ids, min(n, len(ids)))


def generate_markets(n: int) -> pd.DataFrame:
    segments = ["SMB", "Mid-Market", "Enterprise"]
    industries = ["Technology", "Healthcare", "Finance", "Retail", "Manufacturing", "Education"]
    regions = ["North America", "EMEA", "APAC", "LATAM"]
    return pd.DataFrame([{
        "market_id": str(uuid.uuid4()),
        "segment": random.choice(segments),
        "industry": random.choice(industries),
        "region": random.choice(regions),
    } for _ in range(n)])


def generate_products(n: int) -> pd.DataFrame:
    product_names = ["Platform Core", "Analytics Add-on", "API Gateway", "Integrations Hub",
                     "Security Module", "Reporting Suite", "Automation Engine", "Support Plus"]
    return pd.DataFrame([{
        "product_id": str(uuid.uuid4()),
        "product_name": product_names[i % len(product_names)],
        "category": random.choice(PRODUCT_CATEGORIES),
    } for i in range(n)])


def generate_accounts(n: int, markets: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for _ in range(n):
        market_id = sample_valid_ids(markets, "market_id")[0]
        start = fake.date_between(start_date="-3y", end_date="-1y")
        lifecycle = random.choice(LIFECYCLE_STAGES)
        churn_date = fake.date_between(start_date=start, end_date="today") if lifecycle == "churned" and random.random() > 0.5 else None
        rows.append({
            "account_id": str(uuid.uuid4()),
            "market_id": market_id,
            "account_type": random.choice(ACCOUNT_TYPES),
            "company_size": random.choice(COMPANY_SIZES),
            "lifecycle_stage": lifecycle,
            "start_date": start,
            "churn_date": churn_date,
        })
    return pd.DataFrame(rows)


def generate_users(accounts: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for _, acc in accounts.iterrows():
        n_users = random.randint(*CONFIG["num_users_per_account"])
        for _ in range(n_users):
            created = fake.date_time_between(start_date="-2y", end_date="-1m")
            rows.append({
                "user_id": str(uuid.uuid4()),
                "account_id": acc["account_id"],
                "role": random.choice(ROLES),
                "activation_status": random.choice(["active", "pending", "inactive"]),
                "created_at": created,
                "last_active": fake.date_time_between(start_date=created, end_date="now") if random.random() > 0.2 else None,
            })
    return pd.DataFrame(rows)


def generate_subscriptions(accounts: pd.DataFrame, products: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for _, acc in accounts.iterrows():
        n_subs = random.randint(*CONFIG["num_subscriptions_per_account"])
        for _ in range(n_subs):
            product_id = sample_valid_ids(products, "product_id")[0]
            start = fake.date_between(start_date="-2y", end_date="-1m")
            end = fake.date_between(start_date=start, end_date="today") if random.random() > 0.6 else None
            rows.append({
                "subscription_id": str(uuid.uuid4()),
                "account_id": acc["account_id"],
                "product_id": product_id,
                "plan_type": random.choice(PLAN_TYPES),
                "seat_count": random.randint(1, 100),
                "status": random.choice(SUBSCRIPTION_STATUSES),
                "start_date": start,
                "end_date": end,
                "pricing_model": random.choice(PRICING_MODELS),
            })
    return pd.DataFrame(rows)


def generate_revenue(subscriptions: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for _, sub in subscriptions.iterrows():
        n_rev = random.randint(*CONFIG["num_revenue_per_subscription"])
        for _ in range(n_rev):
            event_date = fake.date_between(start_date=sub["start_date"], end_date="today")
            rows.append({
                "revenue_id": str(uuid.uuid4()),
                "subscription_id": sub["subscription_id"],
                "account_id": sub["account_id"],
                "amount": round(random.uniform(100, 50000), 2),
                "revenue_type": random.choice(REVENUE_TYPES),
                "event_date": event_date,
            })
    return pd.DataFrame(rows)


def simulate_activities(
    entities: dict[str, pd.DataFrame],
    activities_config: list,
) -> pd.DataFrame:
    """Generate activity events with timestamps. Relationship-aware FK assignment."""
    log = []
    accounts = entities["Account"]
    users = entities["User"]
    products = entities["Product"]
    subscriptions = entities["Subscription"]

    # Acquire - Account
    for _, acc in accounts.iterrows():
        for _ in range(random.randint(*CONFIG["activities_per_entity"])):
            log.append({
                "activity": "Acquire",
                "account_id": acc["account_id"],
                "timestamp": fake.date_time_between(start_date="-3y", end_date="now"),
            })

    # Activate - User
    for _, user in users.iterrows():
        created = user["created_at"]
        if pd.isna(created):
            created = "-1y"
        for _ in range(random.randint(*CONFIG["activities_per_entity"])):
            log.append({
                "activity": "Activate",
                "user_id": user["user_id"],
                "account_id": user["account_id"],
                "timestamp": fake.date_time_between(start_date=created, end_date="now"),
            })

    # Use - User + Product (many_to_many via usage)
    for _, user in users.iterrows():
        n_products = min(3, len(products)) if len(products) > 0 else 0
        if n_products == 0:
            continue
        product_ids = sample_valid_ids(products, "product_id", n=random.randint(1, n_products))
        for product_id in product_ids:
            for _ in range(random.randint(1, 3)):
                log.append({
                    "activity": "Use",
                    "user_id": user["user_id"],
                    "product_id": product_id,
                    "timestamp": fake.date_time_between(start_date="-1y", end_date="now"),
                })

    # Convert - Account + Subscription
    acc_subs = subscriptions.groupby("account_id")
    for _, acc in accounts.iterrows():
        subs = acc_subs.get_group(acc["account_id"]) if acc["account_id"] in acc_subs.groups else pd.DataFrame()
        for _, sub in subs.iterrows():
            if random.random() > 0.5:
                log.append({
                    "activity": "Convert",
                    "account_id": acc["account_id"],
                    "subscription_id": sub["subscription_id"],
                    "timestamp": fake.date_time_between(start_date=sub["start_date"], end_date="now"),
                })

    # Expand - Account + Subscription
    for _, acc in accounts.iterrows():
        subs = acc_subs.get_group(acc["account_id"]) if acc["account_id"] in acc_subs.groups else pd.DataFrame()
        for _, sub in subs.iterrows():
            if random.random() > 0.6:
                log.append({
                    "activity": "Expand",
                    "account_id": acc["account_id"],
                    "subscription_id": sub["subscription_id"],
                    "timestamp": fake.date_time_between(start_date=sub["start_date"], end_date="now"),
                })

    # Retain - Account
    for _, acc in accounts.iterrows():
        for _ in range(random.randint(*CONFIG["activities_per_entity"])):
            log.append({
                "activity": "Retain",
                "account_id": acc["account_id"],
                "timestamp": fake.date_time_between(start_date="-1y", end_date="now"),
            })

    return pd.DataFrame(log)


def main():
    entities_config = load_yaml("entities")
    activities_config = load_yaml("activities")["activities"]
    relationships_config = load_yaml("relationships")["relationships"]

    # Generate entities in dependency order (relationship-aware)
    markets = generate_markets(CONFIG["num_markets"])
    products = generate_products(CONFIG["num_products"])
    accounts = generate_accounts(CONFIG["num_accounts"], markets)
    users = generate_users(accounts)
    subscriptions = generate_subscriptions(accounts, products)
    revenue = generate_revenue(subscriptions)

    entities = {
        "Market": markets,
        "Product": products,
        "Account": accounts,
        "User": users,
        "Subscription": subscriptions,
        "Revenue": revenue,
    }

    activities = simulate_activities(entities, activities_config)

    # Preview
    for name, df in entities.items():
        print(f"{name}: {df.shape}")
    print("Activities:", activities.shape)

    # Save CSVs
    for name, df in entities.items():
        df.to_csv(f"{name.lower()}.csv", index=False)
    activities.to_csv("activities_log.csv", index=False)
    print("Saved CSVs: market.csv, product.csv, account.csv, user.csv, subscription.csv, revenue.csv, activities_log.csv")


if __name__ == "__main__":
    main()
