import os
import sys
from pathlib import Path

# --- Ensure the script runs from project root ----
PROJECT_ROOT = Path(__file__).resolve().parent.parent
os.chdir(PROJECT_ROOT)

# Add project root to PYTHONPATH so imports work
sys.path.insert(0, str(PROJECT_ROOT))

print("🚀 Running full ETL pipeline...")

# Run each module step-by-step
os.system(f"{sys.executable} -m src.extract.fetch_crypto_data")
os.system(f"{sys.executable} -m src.transform.transform_crypto_data")
os.system(f"{sys.executable} -m src.load.load_crypto_data")

print("🎯 ETL Pipeline Completed!")
