# src/load/load_crypto_data.py

import os
import pandas as pd
import sqlite3
from datetime import datetime
from utils.config import PROCESSED_DATA_PATH, WAREHOUSE_DB_PATH, LOADED_LOG_PATH, EXPECTED_SCHEMA


# ---------------- Utility Functions ---------------- #

def get_loaded_files():
    """Return a set of files already loaded."""
    if not os.path.exists(LOADED_LOG_PATH):
        return set()
    with open(LOADED_LOG_PATH, "r") as f:
        return set(line.strip() for line in f.readlines())


def mark_as_loaded(filename):
    """Mark file as successfully loaded."""
    with open(LOADED_LOG_PATH, "a") as f:
        f.write(filename + "\n")


def connect_to_db():
    """Connect to SQLite warehouse database."""
    os.makedirs(os.path.dirname(WAREHOUSE_DB_PATH), exist_ok=True)
    return sqlite3.connect(WAREHOUSE_DB_PATH)


# ---------------- NEW: Light Schema Validation at LOAD Stage ---------------- #

def validate_schema_at_load(df: pd.DataFrame, filename: str):
    """
    Light validation — matches columns with expected schema 
    (matching transform enhancement 4).
    """
    expected_cols = list(EXPECTED_SCHEMA.keys())
    df_cols = df.columns.tolist()

    missing = [c for c in expected_cols if c not in df_cols]
    extra = [c for c in df_cols if c not in expected_cols]

    # Log and auto-correct (transform stage should already fix these)
    if missing:
        print(f"⚠️ WARNING: Missing columns in {filename}: {missing}. Auto-filling.")
        for col in missing:
            dtype = EXPECTED_SCHEMA[col]
            df[col] = "" if dtype == "str" else 0.0

    if extra:
        print(f"⚠️ WARNING: Extra columns in {filename}: {extra}. Dropping.")
        df.drop(columns=extra, inplace=True)

    # Reorder columns to match database table exactly
    df = df[expected_cols]

    return df


# ---------------- Create Tables ---------------- #

def create_tables(conn):
    """Create warehouse table if not exists."""
    conn.execute("""
        CREATE TABLE IF NOT EXISTS market_data (
            id TEXT,
            symbol TEXT,
            name TEXT,
            current_price REAL,
            market_cap REAL,
            total_volume REAL,
            price_to_volume_ratio REAL,
            market_share_percent REAL,
            etl_timestamp TEXT,
            load_timestamp TEXT
        )
    """)
    conn.commit()


# ---------------- Load Data ---------------- #

def load_to_db(file_path, conn):
    """Insert transformed data into warehouse DB."""
    df = pd.read_csv(file_path)

    # Enhancement 4 support — validate schema before load
    df = validate_schema_at_load(df, os.path.basename(file_path))

    # Add load timestamp
    df["load_timestamp"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # Insert into database
    df.to_sql("market_data", conn, if_exists="append", index=False)


# ---------------- Main ---------------- #

def main():
    print("🚀 Starting LOAD stage...")

    transformed_files = [
        f for f in os.listdir(PROCESSED_DATA_PATH)
        if f.endswith(".csv")
    ]
    loaded_files = get_loaded_files()

    new_files = [f for f in transformed_files if f not in loaded_files]

    if not new_files:
        print("✅ No new transformed files to load.")
        return

    conn = connect_to_db()
    create_tables(conn)

    for file in new_files:
        path = os.path.join(PROCESSED_DATA_PATH, file)
        print(f"📥 Loading file: {file}")

        try:
            load_to_db(path, conn)
            mark_as_loaded(file)
            print(f"✅ Successfully loaded: {file}")
        except Exception as e:
            print(f"❌ Failed to load {file}: {e}")

    conn.close()
    print("🎯 Load stage complete. All new files loaded into the warehouse.")


if __name__ == "__main__":
    main()
