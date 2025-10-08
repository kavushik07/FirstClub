import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime

@st.cache_data  
def load_data():
    bread_df = pd.read_csv("bread_prices_new.csv")
    try:
        comparison_df = pd.read_csv("similar_price_comparison.csv")
    except FileNotFoundError:
        comparison_df = pd.DataFrame(columns=['group_id', 'similar_names', 'lowest_price', 'best_platform', 'best_product', 'best_price'])
        st.warning("similar_price_comparison.csv not found. Run the main script to generate it.")
    return bread_df, comparison_df

bread_df, comparison_df = load_data()

st.title("Bread Price Comparison Dashboard")
st.write(f"Generated on: {datetime.now().strftime('%I:%M %p IST, %B %d, %Y')} (Data scraped as of 02:01 PM IST, October 07, 2025)")

# Raw Data
st.subheader("Scraped Product Data")
st.dataframe(bread_df)

# Summary
st.subheader("Summary Statistics by Platform")
summary = bread_df.groupby('platform')['price_float'].agg(['min', 'max']).round(2)
st.dataframe(summary)

# Price Comparison of Similar Products
st.subheader("Price Comparison of Similar Products Across Platforms")
st.dataframe(comparison_df)

# Filter by Platform
st.subheader("Filter Products by Platform")
selected_platform = st.selectbox("Select Platform", bread_df['platform'].unique())
filtered_df = bread_df[bread_df['platform'] == selected_platform]
st.dataframe(filtered_df)

st.subheader("Insights")
st.write("""
- The dashboard compares bread prices across Blinkit, Zepto, and BigBasket.
- **Best Value**: Products marked as 'best_deal' indicate the lowest price within their group across platforms (from raw data).
- **Price Comparison**: The 'Price Comparison of Similar Products' table shows the best deal among similar products identified by similarity search.
- **Data Note**: Scraping was successful using a hybrid approach (requests for BigBasket, Playwright for Blinkit and Zepto). Adjust PIN codes or selectors if access issues arise.
""")
