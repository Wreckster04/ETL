import pandas as pd

REQUIRED_COLUMNS = {
    "id": str,
    "symbol": str,
    "name": str,
    "current_price": float,
    "market_cap": float,
    "total_volume": float,
}

def validate_schema(df: pd.DataFrame):
    missing = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")
    return True

def validate_dtypes(df: pd.DataFrame):
    for col, dtype in REQUIRED_COLUMNS.items():
        try:
            df[col] = df[col].astype(dtype)
        except:
            raise ValueError(f"Column {col} has invalid data type.")
    return df
