import pandas as pd
import sys
import os
from pathlib import Path
from sqlalchemy import MetaData, Table, Column, String, Float, DateTime, Integer

# Add project root to path
current_dir = Path(__file__).resolve().parent
project_root = current_dir.parent
sys.path.append(str(project_root))

from database.db_connection import get_db_engine

# Paths
cleaned_data_dir = project_root / "data" / "cleaned_csv"

def load_data_to_sql():
    """
    Loads all cleaned CSV files into the SQL database.
    Replaces the table contents if it exists.
    """
    print("Initializing database loading process...")
    
    engine = get_db_engine()
    
    # Define schema explicitly (optional with to_sql but good for control)
    metadata = MetaData()
    
    stock_prices = Table(
        'stock_prices', metadata,
        Column('symbol', String(50), primary_key=True),
        Column('date', DateTime, primary_key=True),
        Column('open', Float),
        Column('high', Float),
        Column('low', Float),
        Column('close', Float),
        Column('volume', Float)  # Float to handle potentially large numbers or NaNs
    )
    
    # Create table
    metadata.create_all(engine)
    
    csv_files = list(cleaned_data_dir.glob("*.csv"))
    print(f"Found {len(csv_files)} files to load.")
    
    total_records = 0
    
    for file_path in csv_files:
        try:
            # Ticker is filename without extension
            symbol = file_path.stem
            
            df = pd.read_csv(file_path)
            
            # Ensure 'symbol' column exists
            df['symbol'] = symbol
            
            # Ensure date is datetime
            df['date'] = pd.to_datetime(df['date'])
            
            # Reorder columns to match schema
            df = df[['symbol', 'date', 'open', 'high', 'low', 'close', 'volume']]
            
            # Load to DB
            # if_exists='append' to add to the table
            df.to_sql('stock_prices', con=engine, if_exists='append', index=False)
            
            total_records += len(df)
            # print(f"Loaded {symbol} - {len(df)} records")
            
        except Exception as e:
            print(f"Error loading {file_path.name}: {e}")
            
    print(f"Successfully loaded {total_records} records into 'stock_prices' table.")

if __name__ == "__main__":
    load_data_to_sql()
