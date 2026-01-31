import os
import yaml
import pandas as pd
import glob
from pathlib import Path

# Paths
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "Data"
OUTPUT_DIR = BASE_DIR / "data" / "csv"

def process_yaml_files():
    """
    Reads all YAML files from DATA_DIR, aggregates data by Ticker,
    and saves them as CSV files in OUTPUT_DIR.
    """
    print(f"Scanning for YAML files in {DATA_DIR}...")
    
    # Dictionary to hold list of records for each ticker
    # Structure: { 'SBIN': [record1, record2, ...], ... }
    stock_data = {}
    
    # Recursive search for .yaml files
    yaml_files = list(DATA_DIR.rglob("*.yaml"))
    print(f"Found {len(yaml_files)} YAML files.")
    
    if not yaml_files:
        print("No YAML files found. Please check the Data directory.")
        return

    for file_path in yaml_files:
        try:
            with open(file_path, 'r') as file:
                data = yaml.safe_load(file)
                
                # The data is expected to be a list of dictionaries
                if isinstance(data, list):
                    for record in data:
                        ticker = record.get('Ticker')
                        if ticker:
                            if ticker not in stock_data:
                                stock_data[ticker] = []
                            
                            # Standardize keys to lowercase for CSV consistency if needed, 
                            # but keeping original structure for now.
                            # Ensuring we have the required columns: date, open, high, low, close, volume, Ticker
                            stock_data[ticker].append(record)
        except Exception as e:
            print(f"Error reading {file_path}: {e}")

    # Create output directory if it doesn't exist
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    
    print(f"Processing data for {len(stock_data)} unique tickers...")
    
    for ticker, records in stock_data.items():
        df = pd.DataFrame(records)
        
        # Select and reorder columns as per requirement: date, open, high, low, close, volume
        # We also keep 'Ticker' or just use the filename to identify. 
        # Requirement: "Each CSV must contain: date, open, high, low, close, volume"
        
        required_columns = ['date', 'open', 'high', 'low', 'close', 'volume']
        
        # Check if columns exist, if not handle gracefully (though structure seems consistent)
        existing_cols = [col for col in required_columns if col in df.columns]
        
        output_df = df[existing_cols]
        
        # Sort by date just in case
        if 'date' in output_df.columns:
            output_df['date'] = pd.to_datetime(output_df['date'])
            output_df = output_df.sort_values(by='date')
        
        output_file = OUTPUT_DIR / f"{ticker}.csv"
        output_df.to_csv(output_file, index=False)
        print(f"Saved {output_file}")

    print("YAML conversion complete.")

if __name__ == "__main__":
    process_yaml_files()
