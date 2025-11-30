# src/extract/crypto_extract.py

import requests
import pandas as pd
from datetime import datetime
import os
from utils.config import COINGECKO_API_URL, RAW_DATA_PATH

os.makedirs(RAW_DATA_PATH, exist_ok=True)

def fetch_crypto_data():
    print("Fetching extended crypto market data...")

    all_data = []
    for page in range(1, 5):  # first 4 pages = up to 1000 coins
        params = {
            "vs_currency": "usd",
            "order": "market_cap_desc",
            "per_page": 250,
            "page": page,
            "sparkline": False
        }
        response = requests.get(COINGECKO_API_URL, params=params)
        if response.status_code == 200:
            all_data.extend(response.json())
        else:
            print(f"⚠️ Page {page} failed with {response.status_code}")

    df = pd.DataFrame(all_data)[["id", "symbol", "name", "current_price", "market_cap", "total_volume"]]
    filename = f"{RAW_DATA_PATH}/crypto_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    df.to_csv(filename, index=False)

    print(f"✅ Data fetched successfully with {len(df)} records and saved to {filename}")

if __name__ == "__main__":
    fetch_crypto_data()
