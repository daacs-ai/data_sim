import pandas as pd
import random
import uuid
from faker import Faker
from datetime import datetime, timedelta

fake = Faker()

# Config - same pattern as original
NUM_RESTAURANTS = 25
NUM_CUSTOMERS = 200
NUM_DELIVERY_PARTNERS = 50
NUM_STAFF = 120
NUM_ORDERS = 600

# Hardcoded values from your entities.yaml to ensure they work
RESTAURANT_CUISINES = ["Italian", "Mexican", "Japanese", "Indian", "American", "French", "Thai", "Mediterranean", "Chinese", "Korean", "Vietnamese"]
RESTAURANT_LOCATIONS = ["New York", "Los Angeles", "Chicago", "Houston", "Miami"]
CUSTOMER_SEGMENTS = ["Business", "Casual", "Family", "Group", "Kids"]
DELIVERY_TIMES = ["10 minutes", "15 minutes", "20 minutes", "25 minutes", "30 minutes"]
DELIVERY_LOCATIONS = ["New York", "Los Angeles", "Chicago", "Houston", "Miami"]
STAFF_ROLES = ["Manager", "Support", "Cook", "Packaging", "Delivery Partner"]
ORDER_SIZES = ["Small", "Medium", "Large"]
ORDER_TYPES = ["Delivery", "Pickup"]
ORDER_VALUES = ["$10", "$20", "$30", "$40", "$50", "$60", "$70"]

print("=== USING HARDCODED VALUES FROM ENTITIES.YAML ===")
print(f"Restaurant cuisines: {RESTAURANT_CUISINES}")
print(f"Restaurant locations: {RESTAURANT_LOCATIONS}")
print(f"Customer segments: {CUSTOMER_SEGMENTS}")
print(f"Staff roles: {STAFF_ROLES}")
print(f"Order sizes: {ORDER_SIZES}")
print(f"Order types: {ORDER_TYPES}")
print(f"Order values: {ORDER_VALUES}")
print("=== END VALUES ===\n")

# 1. Restaurants
restaurants = pd.DataFrame([{
    "restaurant_id": str(uuid.uuid4()),
    "cuisine_type": random.choice(RESTAURANT_CUISINES),
    "location": random.choice(RESTAURANT_LOCATIONS)
} for _ in range(NUM_RESTAURANTS)])

# 2. Customers
customers = pd.DataFrame([{
    "customer_id": str(uuid.uuid4()),
    "customer_segment": random.choice(CUSTOMER_SEGMENTS)
} for _ in range(NUM_CUSTOMERS)])

# 3. Delivery Partners
delivery_partners = pd.DataFrame([{
    "partner_id": str(uuid.uuid4()),
    "delivery_time": random.choice(DELIVERY_TIMES),
    "location": random.choice(DELIVERY_LOCATIONS)
} for _ in range(NUM_DELIVERY_PARTNERS)])

# 4. Staff
staff = pd.DataFrame([{
    "staff_id": str(uuid.uuid4()),
    "role": random.choice(STAFF_ROLES),
    "restaurant_id": random.choice(restaurants["restaurant_id"])  # Link to restaurant
} for _ in range(NUM_STAFF)])

# 5. Orders (linked to Customers, Restaurants, and optionally Delivery Partners)
orders = pd.DataFrame([{
    "order_id": str(uuid.uuid4()),
    "order_size": random.choice(ORDER_SIZES),
    "order_type": random.choice(ORDER_TYPES),
    "order_value": random.choice(ORDER_VALUES),
    "preparation_time": random.choice([5, 10, 15, 20]),  # NEW column
    "is_prepared": random.choice(["Yes", "No"]),         # NEW column
    "is_received": random.choice(["Yes", "No"]),         # NEW column
    "is_cancelled": random.choice(["Yes", "No"]),        # NEW column
    "customer_id": random.choice(customers["customer_id"]),  # Link to customer
    "restaurant_id": random.choice(restaurants["restaurant_id"]),  # Link to restaurant
    "partner_id": random.choice(delivery_partners["partner_id"]) if random.random() > 0.3 else None  # Optional delivery partner
} for _ in range(NUM_ORDERS)])

# 6. Activities: Receive Order, Enqueue Order, Accept Order, Prepare Food, Mark Order Ready, Order Delivery, Order Completed
def simulate_activities():
    activity_log = []
    
    # Receive Order activities
    for order in orders.itertuples():
        activity_log.append({
            "activity": "Receive Order",
            "order_id": order.order_id,
            "timestamp": fake.date_time_between(start_date='-90d', end_date='-60d').strftime('%Y-%m-%d %H:%M:%S')
        })
    
    # Enqueue Order activities
    for order in orders.itertuples():
        activity_log.append({
            "activity": "Enqueue Order",
            "order_id": order.order_id,
            "timestamp": fake.date_time_between(start_date='-60d', end_date='-45d').strftime('%Y-%m-%d %H:%M:%S')
        })
    
    # Accept Order activities
    for order in orders.itertuples():
        activity_log.append({
            "activity": "Accept Order",
            "order_id": order.order_id,
            "timestamp": fake.date_time_between(start_date='-45d', end_date='-30d').strftime('%Y-%m-%d %H:%M:%S')
        })
    
    # Prepare Food activities
    for order in orders.itertuples():
        # Find staff from the same restaurant
        restaurant_staff = staff[staff['restaurant_id'] == order.restaurant_id]
        if not restaurant_staff.empty:
            staff_member = restaurant_staff.sample(1).iloc[0]["staff_id"]
            activity_log.append({
                "activity": "Prepare Food",
                "order_id": order.order_id,
                "staff_id": staff_member,
                "timestamp": fake.date_time_between(start_date='-30d', end_date='-15d').strftime('%Y-%m-%d %H:%M:%S')
            })
    
    # Mark Order Ready activities
    for order in orders.itertuples():
        # Find staff from the same restaurant
        restaurant_staff = staff[staff['restaurant_id'] == order.restaurant_id]
        if not restaurant_staff.empty:
            staff_member = restaurant_staff.sample(1).iloc[0]["staff_id"]
            activity_log.append({
                "activity": "Mark Order Ready",
                "order_id": order.order_id,  # FIXED: include order_id
                "staff_id": staff_member,
                "timestamp": fake.date_time_between(start_date='-15d', end_date='-7d').strftime('%Y-%m-%d %H:%M:%S')
