import os
import sys
from pathlib import Path
import pandas as pd
from sqlalchemy import create_engine, text

# Setup paths
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(BASE_DIR))

from database.db_connection import get_db_engine

def check_file(path, description):
    if path.exists():
        print(f"[OK] {description} found at {path.name}")
        return True
    else:
        print(f"[FAIL] {description} NOT found at {path}")
        return False

def verify_project():
    print("=== PROJECT VERIFICATION START ===\n")
    
    # 1. Check Directory Structure
    steps = [
        (BASE_DIR / "data" / "csv", "CSVs directory"),
        (BASE_DIR / "data" / "cleaned_csv", "Cleaned CSVs directory"),
        (BASE_DIR / "database" / "db_connection.py", "DB Connection script"),
        (BASE_DIR / "scripts" / "yaml_to_csv.py", "YAML to CSV script"),
        (BASE_DIR / "scripts" / "data_cleaning.py", "Data Cleaning script"),
        (BASE_DIR / "scripts" / "sql_loader.py", "SQL Loader script"),
        (BASE_DIR / "scripts" / "analysis.py", "Analysis script"),
        (BASE_DIR / "dashboards" / "streamlit_app.py", "Streamlit App"),
        (BASE_DIR / "dashboards" / "powerbi_dataset.csv", "Power BI Dataset"),
        (BASE_DIR / "README.md", "README"),
        (BASE_DIR / "requirements.txt", "Requirements"),
    ]
    
    all_files_ok = True
    for path, desc in steps:
        if not check_file(path, desc):
            all_files_ok = False
            
    if all_files_ok:
        print("\nAll expected files and directories are present.\n")
    
    # 2. Check Database Data
    print("Checking Database...")
    try:
        engine = get_db_engine()
        with engine.connect() as conn:
            result = conn.execute(text("SELECT count(*) FROM stock_prices"))
            count = result.scalar()
            print(f"[OK] Database connection successful. 'stock_prices' table has {count} rows.")
            
            if count == 0:
                print("[WARN] Database is empty!")
    except Exception as e:
        print(f"[FAIL] Database check failed: {e}")

    # 3. Check Power BI Dataset
    print("\nChecking Power BI Dataset...")
    pb_path = BASE_DIR / "dashboards" / "powerbi_dataset.csv"
    if pb_path.exists():
        try:
            df = pd.read_csv(pb_path)
            print(f"[OK] Power BI dataset is readable. Shape: {df.shape}")
            print(f"Columns: {list(df.columns)}")
        except Exception as e:
            print(f"[FAIL] Could not read Power BI dataset: {e}")
            
    print("\n=== VERIFICATION COMPLETE ===")

if __name__ == "__main__":
    verify_project()
