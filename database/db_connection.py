import os
from sqlalchemy import create_engine
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def get_db_engine():
    """
    Creates and returns a SQLAlchemy engine based on environment variables.
    Defaults to SQLite for local development if Postgres credentials are missing.
    """
    
    db_type = os.getenv("DB_TYPE", "sqlite").lower()
    
    if db_type == "postgres":
        user = os.getenv("DB_USER", "postgres")
        password = os.getenv("DB_PASSWORD", "password")
        host = os.getenv("DB_HOST", "localhost")
        port = os.getenv("DB_PORT", "5432")
        db_name = os.getenv("DB_NAME", "stock_analysis")
        
        db_url = f"postgresql://{user}:{password}@{host}:{port}/{db_name}"
        print(f"Connecting to PostgreSQL database: {db_name}")
        
    elif db_type == "mysql":
        user = os.getenv("DB_USER", "root")
        password = os.getenv("DB_PASSWORD", "")
        host = os.getenv("DB_HOST", "localhost")
        port = os.getenv("DB_PORT", "3306")
        db_name = os.getenv("DB_NAME", "stock_analysis")
        
        db_url = f"mysql+mysqlconnector://{user}:{password}@{host}:{port}/{db_name}"
        print(f"Connecting to MySQL database: {db_name}")
        
    else:
        # Default to SQLite
        base_dir = os.path.dirname(os.path.abspath(__file__))
        db_path = os.path.join(base_dir, "stock_market.db")
        db_url = f"sqlite:///{db_path}"
        print(f"Connecting to SQLite database at {db_path}")

    engine = create_engine(db_url, echo=False)
    return engine
