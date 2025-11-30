import pandas as pd
import os
from datetime import datetime
from utils.config import (
    RAW_DATA_PATH,
    TRANSFORMED_DATA_PATH,
    COLUMN_RENAMES,
    DERIVED_METRICS,
    LOG_FILE,
    PROCESSED_LOG,
    EXPECTED_SCHEMA,
    BAD_RECORDS_LOG_PATH
)


# ---------------- Utility Functions ---------------- #

def log(message: str):
    """Append timestamped log message to pipeline log file."""
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {message}\n")


def get_processed_files():
    if not os.path.exists(PROCESSED_LOG):
        return set()
    with open(PROCESSED_LOG, "r") as f:
        return set(line.strip() for line in f.readlines())


def mark_as_processed(filename: str):
    with open(PROCESSED_LOG, "a") as f:
        f.write(filename + "\n")


def log_bad_records(df: pd.DataFrame, source_file: str, reason: str):
    """Logs records that violate schema, null rules, or type rules."""
    os.makedirs(BAD_RECORDS_LOG_PATH, exist_ok=True)

    filename = f"{BAD_RECORDS_LOG_PATH}/bad_records_{source_file}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"

    df["error_reason"] = reason
    df.to_csv(filename, index=False)

    log(f"🚨 Bad records logged: {filename} ({len(df)} rows)")


# ---------------- Enhancement 4: Data Contract ---------------- #

def validate_schema(df: pd.DataFrame, source_file: str):
    """
    Ensures dataframe follows the EXPECTED_SCHEMA strictly.
    - Adds missing columns with default values
    - Removes extra columns
    - Forces proper type conversion
    - Logs bad records separately
    - Returns cleaned df
    """

    corrected_df = df.copy()
    bad_records = pd.DataFrame()

    for col, col_type in EXPECTED_SCHEMA.items():

        if col not in corrected_df.columns:
            # add missing column
            corrected_df[col] = "" if col_type == "str" else 0.0
            log(f"⚠️ {source_file}: Missing column '{col}' → added default value.")
            continue

        # type enforcement
        if col_type == "float":
            before = corrected_df[col].copy()
            corrected_df[col] = pd.to_numeric(corrected_df[col], errors="coerce")
            invalid = corrected_df[corrected_df[col].isna() & before.notna()]
            if len(invalid):
                log_bad_records(invalid, source_file, f"Invalid float type in {col}")
                corrected_df = corrected_df.drop(invalid.index)

        elif col_type == "str":
            corrected_df[col] = corrected_df[col].astype(str)

    # Remove extra columns not in schema
    extra_cols = [c for c in corrected_df.columns if c not in EXPECTED_SCHEMA]
    if extra_cols:
        log(f"ℹ️ Dropping extra columns: {extra_cols}")
        corrected_df = corrected_df.drop(columns=extra_cols)

    # Final ordering
    corrected_df = corrected_df[list(EXPECTED_SCHEMA.keys())]

    return corrected_df


# ---------------- Main Transformation ---------------- #

def transform_unprocessed_files():
    try:
        os.makedirs(TRANSFORMED_DATA_PATH, exist_ok=True)
        os.makedirs(BAD_RECORDS_LOG_PATH, exist_ok=True)

        raw_files = [f for f in os.listdir(RAW_DATA_PATH) if f.endswith(".csv")]

        if not raw_files:
            log("⚠️ No raw files found for transformation.")
            print("⚠️ No raw files found for transformation.")
            return

        processed = get_processed_files()
        unprocessed = [f for f in raw_files if f not in processed]

        if not unprocessed:
            print("✅ All files already transformed.")
            return

        for file in unprocessed:
            raw_path = os.path.join(RAW_DATA_PATH, file)
            log(f"🔍 Processing raw file: {file}")

            df = pd.read_csv(raw_path)
            log(f"📄 Loaded {len(df)} rows from {file}")

            # Drop rows missing essential fields
            essential_cols = ["id", "symbol", "current_price", "market_cap"]
            bad_rows = df[df[essential_cols].isna().any(axis=1)]
            if len(bad_rows):
                log_bad_records(bad_rows, file, "Missing essential fields")
            df = df.dropna(subset=essential_cols)

            # Rename columns
            df.rename(columns=COLUMN_RENAMES, inplace=True)

            # Derived metrics
            for metric, func in DERIVED_METRICS.items():
                try:
                    df[metric] = func(df)
                    df[metric] = df[metric].replace([float("inf"), -float("inf")], pd.NA)
                except Exception as e:
                    log(f"⚠️ Error computing {metric}: {e}")

            # Add ETL timestamp
            df["etl_timestamp"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            # Enhancement 4: Data Contract Enforcement
            df = validate_schema(df, file)

            # Save transformed file
            output_name = (
                f"transformed_{os.path.splitext(file)[0]}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            )
            output_path = os.path.join(TRANSFORMED_DATA_PATH, output_name)

            df.to_csv(output_path, index=False)

            log(f"💾 Saved transformed file: {output_path}")
            mark_as_processed(file)
            print(f"✅ Successfully transformed: {file}")

        print("🎉 All new raw files transformed successfully.")

    except Exception as e:
        log(f"❌ Transformation failed: {e}")
        print(f"❌ Error during transformation: {e}")


if __name__ == "__main__":
    transform_unprocessed_files()
