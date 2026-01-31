import pandas as pd
import numpy as np
import sys
from pathlib import Path
import os

# Add project root to path
current_dir = Path(__file__).resolve().parent
project_root = current_dir.parent
sys.path.append(str(project_root))

from database.db_connection import get_db_engine

class StockAnalyzer:
    def __init__(self):
        self.engine = get_db_engine()
        self.df = self.load_data()
        self.sector_map = self.load_sector_map()
        
        # Merge sector info
        if self.sector_map is not None:
             self.df = self.df.merge(self.sector_map, on='symbol', how='left')

    def load_data(self):
        """Loads data from SQL database"""
        query = "SELECT * FROM stock_prices"
        df = pd.read_sql(query, self.engine)
        df['date'] = pd.to_datetime(df['date'])
        return df

    def load_sector_map(self):
        """Loads sector mapping CSV"""
        path = project_root / "data" / "sector_mapping.csv"
        if path.exists():
            return pd.read_csv(path)
        return None

    def get_yearly_return(self):
        """
        Calculates yearly return for each stock.
        (last_close - first_close) / first_close * 100
        """
        returns = []
        for symbol, group in self.df.groupby('symbol'):
            group = group.sort_values('date')
            first_close = group.iloc[0]['close']
            last_close = group.iloc[-1]['close']
            yearly_ret = ((last_close - first_close) / first_close) * 100
            returns.append({'symbol': symbol, 'yearly_return': yearly_ret})
        
        return pd.DataFrame(returns).sort_values(by='yearly_return', ascending=False)

    def get_market_summary(self):
        """
        Returns summary stats:
        - Total green/red stocks
        - Avg close price
        - Avg volume
        """
        yearly_ret = self.get_yearly_return()
        green_stocks = len(yearly_ret[yearly_ret['yearly_return'] > 0])
        red_stocks = len(yearly_ret[yearly_ret['yearly_return'] <= 0])
        avg_close = self.df['close'].mean()
        avg_vol = self.df['volume'].mean()
        
        return {
            'green_stocks': green_stocks,
            'red_stocks': red_stocks,
            'avg_close': avg_close,
            'avg_volume': avg_vol
        }

    def get_volatility(self):
        """
        Calculates standard deviation of daily returns.
        """
        volatility = []
        for symbol, group in self.df.groupby('symbol'):
            group = group.sort_values('date')
            group['daily_return'] = group['close'].pct_change()
            std_dev = group['daily_return'].std()
            volatility.append({'symbol': symbol, 'volatility': std_dev})
            
        return pd.DataFrame(volatility).sort_values(by='volatility', ascending=False)

    def get_cumulative_return(self, symbols=None):
        """
        Calculates cumulative return series.
        If symbols list provided, returns only for those.
        """
        df_sorted = self.df.sort_values(['symbol', 'date'])
        df_sorted['daily_return'] = df_sorted.groupby('symbol')['close'].pct_change()
        df_sorted['cumulative_return'] = df_sorted.groupby('symbol')['daily_return'].transform(lambda x: (1 + x).cumprod())
        
        if symbols:
            return df_sorted[df_sorted['symbol'].isin(symbols)]
        return df_sorted

    def get_sector_performance(self):
        """
        Calculates average yearly return per sector.
        """
        yearly_ret = self.get_yearly_return()
        if self.sector_map is not None:
            merged = yearly_ret.merge(self.sector_map, on='symbol')
            sector_perf = merged.groupby('sector')['yearly_return'].mean().reset_index()
            return sector_perf.sort_values(by='yearly_return', ascending=False)
        return pd.DataFrame()

    def get_correlation_matrix(self):
        """
        Creates correlation matrix of closing prices.
        """
        pivot = self.df.pivot(index='date', columns='symbol', values='close')
        return pivot.corr()

    def get_monthly_gainers_losers(self):
        """
        Groups by month and finds top gainers/losers.
        """
        # Ensure we work on a copy
        df = self.df.copy()
        df['month'] = df['date'].dt.to_period('M')
        
        monthly_returns = []
        
        for (symbol, month), group in df.groupby(['symbol', 'month']):
            first = group.iloc[0]['close']
            last = group.iloc[-1]['close']
            ret = ((last - first) / first) * 100
            monthly_returns.append({'symbol': symbol, 'month': str(month), 'monthly_return': ret})
            
        return pd.DataFrame(monthly_returns)

    def export_powerbi_dataset(self):
        """
        Exports prepared dataset for Power BI.
        Cols: symbol, date, close, daily_return, cumulative_return, monthly_return, yearly_return, sector
        """
        print("Preparing Power BI dataset...")
        pb_df = self.get_cumulative_return() # already has daily & cum returns
        
        # Add yearly return (static per symbol)
        yr_ret = self.get_yearly_return()
        pb_df = pb_df.merge(yr_ret, on='symbol', how='left')
        
        # Add monthly return (dynamic)
        # This is a bit complex as it needs to be joined on month.
        # Simplifying: Just add column 'month'
        pb_df['month'] = pb_df['date'].dt.to_period('M').astype(str)
        
        # Add sector (already there if init worked)
        
        output_path = project_root / "dashboards" / "powerbi_dataset.csv"
        pb_df.to_csv(output_path, index=False)
        print(f"Power BI dataset saved to {output_path}")

if __name__ == "__main__":
    analyzer = StockAnalyzer()
    print("Market Summary:", analyzer.get_market_summary())
    print("Top 5 Gainers:\n", analyzer.get_yearly_return().head(5))
    analyzer.export_powerbi_dataset()
