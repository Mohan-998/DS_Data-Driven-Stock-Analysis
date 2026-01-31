import pandas as pd
from pathlib import Path
import os

# Paths
BASE_DIR = Path(__file__).resolve().parent.parent
INPUT_DIR = BASE_DIR / "data" / "csv"
OUTPUT_DIR = BASE_DIR / "data" / "cleaned_csv"

def clean_data():
    """
    Reads CSV files from INPUT_DIR, cleans them, and saves to OUTPUT_DIR.
    Cleaning steps:
    - Convert date to datetime
    - Sort by date
    - Remove duplicates
    - Handle missing values
    - Validate numeric columns
    - Ensure volume >= 0
    """
    print(f"Starting data cleaning process...")
    
    if not INPUT_DIR.exists():
        print(f"Input directory {INPUT_DIR} does not exist. Run yaml_to_csv.py first.")
        return

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    
    csv_files = list(INPUT_DIR.glob("*.csv"))
    print(f"Found {len(csv_files)} CSV files to clean.")
    
    cleaned_count = 0
    
    for file_path in csv_files:
        try:
            df = pd.read_csv(file_path)
            
            # 1. Convert date to datetime
            if 'date' in df.columns:
                df['date'] = pd.to_datetime(df['date'], errors='coerce')
                # Drop rows where date could not be parsed
                df = df.dropna(subset=['date'])
            else:
                print(f"Skipping {file_path.name}: 'date' column missing.")
                continue

            # 2. Sort by date
            df = df.sort_values(by='date')

            # 3. Remove duplicates
            # Duplicates based on date are problematic for time series
            df = df.drop_duplicates(subset=['date'], keep='last')

            # 4. Validate numeric columns and handle missing values
            req_numeric_cols = ['open', 'high', 'low', 'close', 'volume']
            for col in req_numeric_cols:
                if col in df.columns:
                    df[col] = pd.to_numeric(df[col], errors='coerce')
            
            # Drop rows with NaN in critical columns
            df = df.dropna(subset=req_numeric_cols)

            # 5. Ensure Volume >= 0
            if 'volume' in df.columns:
                df = df[df['volume'] >= 0]

            # Save cleaned data
            output_file = OUTPUT_DIR / file_path.name
            df.to_csv(output_file, index=False)
            cleaned_count += 1
            # print(f"Cleaned {file_path.name}") # Optional logging

        except Exception as e:
            print(f"Error cleaning {file_path.name}: {e}")

    print(f"Data cleaning complete. {cleaned_count}/{len(csv_files)} files processed.")

if __name__ == "__main__":
    clean_data()
