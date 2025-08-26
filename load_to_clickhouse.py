#!/usr/bin/env python3
"""
Script to automatically load CSV files into ClickHouse
Run this after running stimulation.py to load the generated data
"""

import clickhouse_connect
import os
import sys
from pathlib import Path
import pandas as pd

# ClickHouse connection settings
CLICKHOUSE_HOST = "3.108.206.137"
CLICKHOUSE_PORT = 8123
CLICKHOUSE_USER = "nidhi"
CLICKHOUSE_PASSWORD = "nidhi"
CLICKHOUSE_DATABASE = "swiggy"  # Use default database where you might have more privileges

# CSV files to load
CSV_FILES = [
    "restaurants.csv",
    "customers.csv", 
    "delivery_partners.csv",
    "staff.csv",
    "orders.csv",
    "activities_log.csv"
]

def get_clickhouse_client():
    """Get ClickHouse client connection"""
    try:
        client = clickhouse_connect.get_client(
            host=CLICKHOUSE_HOST,
            port=CLICKHOUSE_PORT,
            username=CLICKHOUSE_USER,
            password=CLICKHOUSE_PASSWORD,
            database=CLICKHOUSE_DATABASE
        )
        return client
    except Exception as e:
        print(f"Error connecting to ClickHouse: {e}")
        return None

def create_database():
    """Check if database exists and can be accessed"""
    print("Checking database access...")
    try:
        client = clickhouse_connect.get_client(
            host=CLICKHOUSE_HOST,
            port=CLICKHOUSE_PORT,
            username=CLICKHOUSE_USER,
            password=CLICKHOUSE_PASSWORD,
            database=CLICKHOUSE_DATABASE
        )
        
        # Test connection by running a simple query
        result = client.query("SELECT 1")
        print(f"✓ Database {CLICKHOUSE_DATABASE} is accessible")
        client.close()
        return True
    except Exception as e:
        print(f"✗ Cannot access database {CLICKHOUSE_DATABASE}: {e}")
        print("Please ensure the database exists and you have access to it.")
        return False

def create_tables():
    """Create missing tables in swiggy database"""
    print("Creating missing tables in swiggy database...")
    
    client = get_clickhouse_client()
    if not client:
        return False
    
    required_tables = ["restaurants", "customers", "delivery_partners", "staff", "orders", "activities"]
    missing_tables = []
    
    # First check which tables exist
    try:
        for table_name in required_tables:
            try:
                result = client.query(f"SELECT 1 FROM {table_name} LIMIT 1")
                print(f"✓ Table {table_name} already exists in swiggy database")
            except Exception as e:
                print(f"✗ Table {table_name} does not exist - will create it")
                missing_tables.append(table_name)
        
        # Now create the missing tables
        if missing_tables:
            print(f"\nCreating {len(missing_tables)} missing tables...")
            
            table_definitions = {
                "restaurants": """
                    CREATE TABLE restaurants (
                        restaurant_id String,
                        cuisine_type String,
                        location String
                    ) ENGINE = MergeTree() ORDER BY restaurant_id
                """,
                
                "customers": """
                    CREATE TABLE customers (
                        customer_id String,
                        customer_segment String
                    ) ENGINE = MergeTree() ORDER BY customer_id
                """,
                
                "delivery_partners": """
                    CREATE TABLE delivery_partners (
                        partner_id String,
                        delivery_time String,
                        location String
                    ) ENGINE = MergeTree() ORDER BY partner_id
                """,
                
                "staff": """
                    CREATE TABLE staff (
                        staff_id String,
                        role String,
                        restaurant_id String
                    ) ENGINE = MergeTree() ORDER BY staff_id
                """,
                
                "orders": """
                    CREATE TABLE orders (
                        order_id String,
                        order_size String,
                        order_type String,
                        order_value String,
                        customer_id String,
                        restaurant_id String,
                        partner_id Nullable(String)
                    ) ENGINE = MergeTree() ORDER BY order_id
                """,
                
                "activities": """
                    CREATE TABLE activities (
                        activity String,
                        order_id String,
                        staff_id Nullable(String),
                        partner_id Nullable(String),
                        timestamp DateTime
                    ) ENGINE = MergeTree() ORDER BY timestamp
                """
            }
            
            for table_name in missing_tables:
                if table_name in table_definitions:
                    print(f"Creating table: {table_name}")
                    try:
                        client.command(table_definitions[table_name])
                        print(f"✓ Table {table_name} created successfully")
                    except Exception as e:
                        print(f"✗ Failed to create table {table_name}: {e}")
                        client.close()
                        return False
        else:
            print("All required tables already exist!")
        
        client.close()
        return True
        
    except Exception as e:
        print(f"✗ Failed to create tables: {e}")
        client.close()
        return False

def load_csv_data():
    """Load all CSV files into ClickHouse"""
    print("\nLoading CSV data into ClickHouse...")
    
    client = get_clickhouse_client()
    if not client:
        return False
    
    try:
        for csv_file in CSV_FILES:
            if not os.path.exists(csv_file):
                print(f"✗ CSV file not found: {csv_file}")
                continue
                
            print(f"Loading {csv_file}...")
            
            # Get table name from CSV filename - keep underscores
            table_name = csv_file.replace('.csv', '')
            if table_name == "activities_log":
                table_name = "activities"
            
            print(f"  Using table name: {table_name}")
            
            # Read CSV file using pandas
            df = pd.read_csv(csv_file)
            
            # Handle data type issues
            if table_name == "activities":
                # Convert timestamp column to proper datetime format for ClickHouse
                if 'timestamp' in df.columns:
                    df['timestamp'] = pd.to_datetime(df['timestamp'], format='%Y-%m-%d %H:%M:%S', errors='coerce')
                    # Remove rows with invalid timestamps
                    df = df.dropna(subset=['timestamp'])
                    print(f"  Processed {len(df)} rows with valid timestamps")
            
            # Clean up any NaN values in non-timestamp columns
            if table_name != "activities":
                df = df.fillna('')
            else:
                # For activities, only fill NaN in non-timestamp columns
                for col in df.columns:
                    if col != 'timestamp':
                        df[col] = df[col].fillna('')
            
            # Convert non-timestamp columns to string to avoid type issues
            for col in df.columns:
                if col != 'timestamp' or table_name != "activities":
                    df[col] = df[col].astype(str)
            
            print(f"  DataFrame shape: {df.shape}")
            print(f"  Columns: {list(df.columns)}")
            
            # Insert data
            client.insert_df(table_name, df)
            print(f"✓ {csv_file} loaded successfully into {table_name}")
        
        client.close()
        return True
    except Exception as e:
        print(f"✗ Failed to load CSV data: {e}")
        import traceback
        traceback.print_exc()
        client.close()
        return False

def verify_data():
    """Verify that data was loaded correctly"""
    print("\nVerifying loaded data...")
    
    client = get_clickhouse_client()
    if not client:
        return
    
    tables = ["restaurants", "customers", "delivery_partners", "staff", "orders", "activities"]
    
    try:
        for table in tables:
            count_query = f"SELECT count() FROM {table}"
            result = client.query(count_query)
            count = result.result_rows[0][0]
            print(f"✓ {table}: {count} rows")
        
        client.close()
    except Exception as e:
        print(f"✗ Failed to verify data: {e}")
        client.close()

def main():
    """Main function"""
    print("=== ClickHouse CSV Loader ===")
    print(f"Working directory: {os.getcwd()}")
    print(f"CSV files to load: {CSV_FILES}")
    print(f"Connecting to: {CLICKHOUSE_HOST}:{CLICKHOUSE_PORT}")
    print(f"Database: {CLICKHOUSE_DATABASE}")
    print()
    
    # Check if CSV files exist
    missing_files = [f for f in CSV_FILES if not os.path.exists(f)]
    if missing_files:
        print("✗ Missing CSV files:")
        for f in missing_files:
            print(f"  - {f}")
        print("\nPlease run stimulation.py first to generate the CSV files.")
        sys.exit(1)
    
    # Check database access
    if not create_database():
        print("Failed to access database. Exiting.")
        sys.exit(1)
    
    # Create missing tables in swiggy database
    if not create_tables():
        print("Failed to create required tables in swiggy database. Exiting.")
        sys.exit(1)
    
    # Load data
    if not load_csv_data():
        print("Failed to load CSV data. Exiting.")
        sys.exit(1)
    
    # Verify data
    verify_data()
    
    print("\n=== All CSV files loaded successfully! ===")
    print("You can now query your data in ClickHouse.")

if __name__ == "__main__":
    main() 