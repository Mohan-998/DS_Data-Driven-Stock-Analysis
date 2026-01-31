# Data-Driven Stock Analysis: Organizing, Cleaning, and Visualizing Market Trends

## Overview
This project is a comprehensive data engineering and analysis pipeline for Nifty 50 stock market data. It handles the complete lifecycle from raw YAML data ingestion to interactive dashboard visualization, designed with production-quality standards.

## Architecture
```mermaid
graph LR
    A[Raw YAML Data] -->|yaml_to_csv| B[Raw CSVs]
    B -->|data_cleaning| C[Cleaned CSVs]
    C -->|sql_loader| D[(SQL Database)]
    D -->|analysis.py| E[Analysis Metrics]
    D -->|analysis.py| F[Power BI Dataset]
    E -->|streamlit_app| G[[Streamlit Dashboard]]
```

## Tech Stack
- **Language**: Python 3.8+
- **Data Manipulation**: Pandas, PyYAML
- **Database**: PostgreSQL / MySQL (SQLite support included)
- **ORM**: SQLAlchemy
- **Visualization**: Streamlit, Matplotlib, Seaborn
- **Utilities**: Python-dotenv

## Directory Structure
```
project/
│── data/
│   ├── csv/             # Generated stock-wise CSVs
│   ├── cleaned_csv/     # Cleaned and validated CSVs
│   └── sector_mapping.csv # Sector classification
│── database/
│   ├── db_connection.py # SQLAlchemy connection handler
│   └── stock_market.db  # Default SQLite database
│── scripts/
│   ├── yaml_to_csv.py   # ETL: YAML -> CSV
│   ├── data_cleaning.py # ETL: Cleaning Pipeline
│   ├── sql_loader.py    # ETL: CSV -> SQL
│   └── analysis.py      # Core Analysis & Power BI Export
│── dashboards/
│   ├── streamlit_app.py # Interactive Dashboard
│   └── powerbi_dataset.csv # Generated dataset for BI
│── requirements.txt     # Dependencies
└── README.md            # Documentation
```

## Setup & Installation

1. **Clone the repository** through your preferred method.

2. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Database Configuration**:
   Create a `.env` file in the root directory (optional). If not provided, the project defaults to a local SQLite database (`database/stock_market.db`).
   
   **For PostgreSQL:**
   ```
   DB_TYPE=postgres
   DB_USER=your_user
   DB_PASSWORD=your_password
   DB_HOST=localhost
   DB_PORT=5432
   DB_NAME=stock_analysis
   ```

## How to Run the Pipeline

Run the scripts in the following order:

1.  **Ingest Data (YAML to CSV)**:
    ```bash
    python scripts/yaml_to_csv.py
    ```

2.  **Clean Data**:
    ```bash
    python scripts/data_cleaning.py
    ```

3.  **Load to Database**:
    ```bash
    python scripts/sql_loader.py
    ```
    *Note: This creates the `stock_prices` table and inserts validated data.*

4.  **Run Analysis & Generate BI Dataset**:
    ```bash
    python scripts/analysis.py
    ```
    *Outputs `dashboards/powerbi_dataset.csv`.*

5.  **Launch Dashboard**:
    ```bash
    streamlit run dashboards/streamlit_app.py
    ```

## Dashboard Features
- **Key Metrics**: Real-time summary of Gainers, Losers, and Market Averages.
- **Market Overview**: Top 10 Gainers/Losers, Sector Performance.
- **Detailed Analysis**: Interactive charts for individual stocks including Volatility and Monthly returns.
- **Correlation Heatmap**: Visualizing market relationships.

## Power BI Integration
Import `dashboards/powerbi_dataset.csv` into Power BI to create custom reports. The dataset is pre-calculated with:
- Daily, Monthly, Yearly Returns
- Cumulative Returns
- Sector Information
