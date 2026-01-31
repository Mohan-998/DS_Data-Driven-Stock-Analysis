import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import sys
from pathlib import Path

# Add project root to path
current_dir = Path(__file__).resolve().parent
project_root = current_dir.parent
sys.path.append(str(project_root))

from scripts.analysis import StockAnalyzer

# Page Config
st.set_page_config(
    page_title="Stock Market Analysis",
    page_icon="📈",
    layout="wide"
)

# Custom CSS for aesthetics
st.markdown("""
<style>
    .metric-card {
        background-color: #f0f2f6;
        padding: 15px;
        border-radius: 10px;
        box-shadow: 2px 2px 5px rgba(0,0,0,0.1);
    }
    .stApp {
        background-color: #ffffff;
    }
</style>
""", unsafe_allow_html=True)

@st.cache_resource
def load_analyzer():
    return StockAnalyzer()

try:
    analyzer = load_analyzer()
    st.sidebar.success("Data Loaded Successfully from Database")
except Exception as e:
    st.error(f"Failed to load data: {e}")
    st.stop()

# Title
st.title("📊 Data-Driven Stock Analysis: Nifty 50")
st.markdown("Comprehensive analysis of Nifty 50 stocks including returns, volatility, and sector performance.")

# Sidebar
st.sidebar.header("Filters")
selected_stock = st.sidebar.selectbox("Select Stock for Detail View", analyzer.df['symbol'].unique())

# --- Top Level Metrics ---
market_summary = analyzer.get_market_summary()

col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric("Total Stocks", 50)
with col2:
    st.metric("Green Stocks (Positive Yearly)", market_summary['green_stocks'], delta="Gainers", delta_color="normal")
with col3:
    st.metric("Red Stocks (Negative Yearly)", market_summary['red_stocks'], delta="-Losers", delta_color="inverse")
with col4:
    st.metric("Avg Close Price", f"₹ {market_summary['avg_close']:.2f}")

st.markdown("---")

# --- Tabs for Analysis ---
tab1, tab2, tab3, tab4 = st.tabs(["📈 Market Overview", "🏢 Sector Performance", "📉 Volatility & Risk", "🔍 Stock Details"])

with tab1:
    st.subheader("Top Gainers & Losers (Yearly Return)")
    
    yearly_ret = analyzer.get_yearly_return()
    
    col_g, col_l = st.columns(2)
    
    with col_g:
        st.markdown("### 🟢 Top 10 Gainers")
        top_10 = yearly_ret.head(10)
        st.dataframe(top_10.style.format({'yearly_return': "{:.2f}%"}), width="stretch")
        
    with col_l:
        st.markdown("### 🔴 Top 10 Losers")
        bottom_10 = yearly_ret.tail(10).sort_values(by='yearly_return')
        st.dataframe(bottom_10.style.format({'yearly_return': "{:.2f}%"}), width="stretch")

    st.subheader("Cumulative Returns of Top 5 Stocks")
    top_5_symbols = top_10['symbol'].head(5).tolist()
    cum_ret = analyzer.get_cumulative_return(symbols=top_5_symbols)
    
    # Pivot for line chart
    cum_ret_pivot = cum_ret.pivot(index='date', columns='symbol', values='cumulative_return')
    st.line_chart(cum_ret_pivot)

with tab2:
    st.subheader("Sector-wise Average Yearly Return")
    sector_perf = analyzer.get_sector_performance()
    
    if not sector_perf.empty:
        fig, ax = plt.subplots(figsize=(10, 6))
        sns.barplot(data=sector_perf, x='yearly_return', y='sector', palette='viridis', ax=ax)
        ax.set_title("Average Yearly Return by Sector")
        ax.set_xlabel("Return (%)")
        st.pyplot(fig)
    else:
        st.warning("Sector mapping not available.")

with tab3:
    col_vol, col_corr = st.columns([1, 1])
    
    with col_vol:
        st.subheader("Top 10 Most Volatile Stocks")
        volatility = analyzer.get_volatility()
        st.bar_chart(volatility.set_index('symbol').head(10)['volatility'])
        
    with col_corr:
        st.subheader("Stock Correlation Heatmap")
        st.markdown("Correlations based on daily closing prices.")
        corr_matrix = analyzer.get_correlation_matrix()
        
        # Displaying a large heatmap might be messy, let's allow user to pick subset or show full
        # Showing full for now but simplified
        fig, ax = plt.subplots(figsize=(10, 8))
        sns.heatmap(corr_matrix, cmap='coolwarm', ax=ax)
        st.pyplot(fig)

with tab4:
    st.subheader(f"Analysis for {selected_stock}")
    
    stock_df = analyzer.df[analyzer.df['symbol'] == selected_stock].sort_values('date')
    
    # Stock Metrics
    latest_close = stock_df.iloc[-1]['close']
    first_close = stock_df.iloc[0]['close']
    total_ret = ((latest_close - first_close)/first_close) * 100
    avg_vol = stock_df['volume'].mean()
    
    m1, m2, m3 = st.columns(3)
    m1.metric("Current Price", f"₹ {latest_close:.2f}")
    m2.metric("Total Yearly Return", f"{total_ret:.2f}%", delta=f"{total_ret:.2f}%")
    m3.metric("Avg Volume", f"{int(avg_vol):,}")
    
    st.line_chart(stock_df.set_index('date')['close'])
    
    st.subheader("Monthly Returns")
    # Resample to get monthly bar chart for this stock
    monthly_df = stock_df.set_index('date').resample('M')['close'].last().pct_change() * 100
    st.bar_chart(monthly_df)

# Footer
st.markdown("---")
st.markdown("Developed for Data-Driven Stock Analysis Project")
