import streamlit as st
from nsepython import index_pe_pb_iv
import pandas as pd
import plotly.express as px
from datetime import datetime, timedelta

st.set_page_config(page_title="Indian Index Valuation Dash", layout="wide")

st.title("📈 Indian Index Valuation Dashboard")
st.write("Compare current PE, PB, and Div Yield with historical averages.")

# 1. Sidebar Controls
with st.sidebar:
    index_name = st.selectbox("Select Index", ["NIFTY 50", "NIFTY 500", "NIFTY BANK", "NIFTY MIDCAP 100", "NIFTY SMALLCAP 100"])
    years = st.slider("Historical Period (Years)", 1, 10, 5)

# 2. Fetch Data
@st.cache_data(ttl=3600) # Cache for 1 hour to stay fast
def get_historical_data(name, years_back):
    end_date = datetime.now().strftime("%d-%b-%Y")
    start_date = (datetime.now() - timedelta(days=years_back*365)).strftime("%d-%b-%Y")
    data = index_pe_pb_iv(name, start_date, end_date)
    return pd.DataFrame(data)

try:
    df = get_historical_data(index_name, years)
    df['P/E'] = pd.to_numeric(df['P/E'])
    
    # 3. Calculations for CFA Analysis
    current_pe = df['P/E'].iloc[0]
    mean_pe = df['P/E'].mean()
    std_pe = df['P/E'].std()
    z_score = (current_pe - mean_pe) / std_pe

    # 4. Display Metrics
    col1, col2, col3 = st.columns(3)
    col1.metric("Current PE", round(current_pe, 2))
    col2.metric("Historical Mean", round(mean_pe, 2))
    col3.metric("Z-Score", round(z_score, 2), delta_color="inverse")
    
    if z_score > 1:
        st.warning("⚠️ Market is technically Overvalued (Z > 1)")
    elif z_score < -1:
        st.success("✅ Market is technically Undervalued (Z < -1)")
    else:
        st.info("⚖️ Market is near Fair Value")

    # 5. Visualization
    fig = px.line(df, x='Date', y='P/E', title=f"{index_name} PE Ratio vs Time")
    fig.add_hline(y=mean_pe, line_dash="dash", line_color="red", annotation_text="Mean")
    st.plotly_chart(fig, use_container_width=True)

except Exception as e:
    st.error(f"Waiting for NSE Data... or error: {e}")
