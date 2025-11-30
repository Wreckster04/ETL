import os
import pandas as pd

# ================== 1️⃣ API Configuration ==================
COINGECKO_API_URL = "https://api.coingecko.com/api/v3/coins/markets"
PARAMS = {
    "vs_currency": "usd",
    "order": "market_cap_desc",
    "per_page": 20,
    "page": 1,
    "sparkline": False,
}

# ================== 2️⃣ Directory Paths ==================
BASE_DIR = os.path.dirname(os.path.dirname(__file__))

DATA_DIR = os.path.join(BASE_DIR, "data")
RAW_DATA_PATH = os.path.join(DATA_DIR, "raw")
TRANSFORMED_DATA_PATH = os.path.join(DATA_DIR, "processed")
PROCESSED_LOG = os.path.join(DATA_DIR, "processed_log.txt")
DB_PATH = os.path.join(DATA_DIR, "crypto_data.db")
LOG_FILE = os.path.join(DATA_DIR, "pipeline.log")

# NEW ➜ Dirty (bad) records log
BAD_RECORDS_LOG_PATH = os.path.join(DATA_DIR, "bad_records")

# Ensure directories exist
os.makedirs(RAW_DATA_PATH, exist_ok=True)
os.makedirs(TRANSFORMED_DATA_PATH, exist_ok=True)
os.makedirs(BAD_RECORDS_LOG_PATH, exist_ok=True)

# ================== 3️⃣ Transform Configuration ==================
COLUMN_RENAMES = {
    "id": "crypto_id",
    "symbol": "symbol",
    "name": "name",
    "current_price": "price_usd",
    "market_cap": "market_cap_usd",
    "total_volume": "volume_usd",
}

DERIVED_METRICS = {
    "price_to_volume_ratio": lambda df: df["price_usd"]
    / df["volume_usd"].replace(0, pd.NA),
    "market_share_percent": lambda df: (df["market_cap_usd"]
                                        / df["market_cap_usd"].sum())
    * 100,
}

# ❗ MUST BE A DICTIONARY (for schema validation)
EXPECTED_SCHEMA = {
    "crypto_id": "str",
    "symbol": "str",
    "name": "str",
    "price_usd": "float",
    "market_cap_usd": "float",
    "volume_usd": "float",
    "price_to_volume_ratio": "float",
    "market_share_percent": "float",
    "etl_timestamp": "str",
}

# ================== 4️⃣ Database / Table Naming ==================
TABLE_NAME = "crypto_market_data"

# ================== 5️⃣ Scheduler Config ==================
SCHEDULE_INTERVAL = 10

# ================== 6️⃣ Load Stage ==================
PROCESSED_DATA_PATH = os.path.join(DATA_DIR, "processed")
WAREHOUSE_DB_PATH = os.path.join(DATA_DIR, "warehouse", "crypto_warehouse.db")
LOADED_LOG_PATH = os.path.join(DATA_DIR, "loaded_log.txt")

os.makedirs(os.path.dirname(WAREHOUSE_DB_PATH), exist_ok=True)
