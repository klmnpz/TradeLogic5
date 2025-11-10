
import streamlit as st
import pandas as pd
import numpy as np
import yfinance as yf
from datetime import datetime
import plotly.graph_objects as go
import base64

# ---- Page Config ----
st.set_page_config(page_title="TradeLogic", page_icon="📊", layout="wide")

# ---- Custom CSS ----
st.markdown("""
<style>
body {
    background-color: #F5F5F5;
    color: #333333;
    font-family: 'Helvetica', sans-serif;
}
.stButton>button {
    background: linear-gradient(90deg,#0F4C75,#00B7C2);
    color: white;
    border-radius: 8px;
    padding: 0.5rem 1rem;
}
.metric-card {
    background: white;
    padding: 20px;
    border-radius: 15px;
    box-shadow: 0 4px 15px rgba(0,0,0,0.1);
    text-align: center;
    margin-bottom: 20px;
}
.stTabs [role="tab"] {
    font-size: 18px;
}
</style>
""", unsafe_allow_html=True)

# ---- Assets ----
LOGO = "assets/logo.png"
DEMO_CHART = "assets/demo_chart.png"

# ---- Sidebar ----
st.sidebar.image(LOGO, use_column_width=True)
st.sidebar.markdown("### Learn. Simulate. Invest Wisely.")
st.sidebar.markdown("---")

# ---- Tabs ----
tabs = st.tabs(["📊 Backtest", "🎓 Learn & Quiz", "🤖 AI Insights", "💬 About"])

# =======================
# 1️⃣ Backtest
# =======================
with tabs[0]:
    st.header("Backtest Your Strategy")
    col1, col2 = st.columns([2,1])

    with col1:
        ticker = st.text_input("Ticker Symbol", value="AAPL").upper()
        start_date = st.date_input("Start Date", datetime(2023,1,1))
        end_date = st.date_input("End Date", datetime.today())
        strategy = st.selectbox("Strategy", ["Moving Average Crossover", "Momentum", "RSI Indicator"])
    with col2:
        optimize = st.button("AI Optimizer")

    if st.button("Run Backtest"):
        df = yf.download(ticker, start=start_date, end=end_date)
        if df.empty:
            st.error("No data found for this ticker.")
        else:
            # ---- Strategy Calculation ----
            df['SMA50'] = df['Close'].rolling(50).mean()
            df['SMA200'] = df['Close'].rolling(200).mean()
            df['Signal'] = 0
            df['Signal'][50:] = np.where(df['SMA50'][50:] > df['SMA200'][50:], 1, -1)
            df['Return'] = df['Close'].pct_change() * df['Signal'].shift(1)
            df['Cumulative'] = (1+df['Return']).cumprod()

            # ---- Metrics ----
            total_return = round(df['Cumulative'].iloc[-1]-1,4)
            sharpe = round(df['Return'].mean()/df['Return'].std()*np.sqrt(252),4)
            max_dd = round((df['Cumulative'].cummax()-df['Cumulative']).max(),4)
            trades = int(df['Signal'].diff().abs().sum()/2)

            col1, col2, col3, col4 = st.columns(4)
            for col, label, value in zip(
                [col1, col2, col3, col4],
                ["Total Return", "Sharpe Ratio", "Max Drawdown", "Number of Trades"],
                [f"{total_return*100}%", sharpe, f"{max_dd*100}%", trades]
            ):
                col.markdown(f'<div class="metric-card"><h4>{label}</h4><h2>{value}</h2></div>', unsafe_allow_html=True)

            # ---- Plot ----
            fig = go.Figure()
            fig.add_trace(go.Scatter(x=df.index, y=df['Close'], mode='lines', name='Close', line=dict(color='#0F4C75')))
            fig.add_trace(go.Scatter(x=df.index, y=df['SMA50'], mode='lines', name='SMA50', line=dict(color='#00B7C2', dash='dash')))
            fig.add_trace(go.Scatter(x=df.index, y=df['SMA200'], mode='lines', name='SMA200', line=dict(color='#FF5733', dash='dash')))

buys = df[df['Signal']==1]
            sells = df[df['Signal'] == -1]
            fig.add_trace(go.Scatter(x=buys.index, y=buys['Close'], mode='markers', name='Buy', marker=dict(color='green', symbol='triangle-up', size=12)))
            fig.add_trace(go.Scatter(x=sells.index, y=sells['Close'], mode='markers', name='Sell', marker=dict(color='red', symbol='triangle-down', size=12)))

            fig.update_layout(title=f"{ticker} Strategy Backtest", template="plotly_white", height=500)
            st.plotly_chart(fig, use_container_width=True)

            # ---- Download CSV ----
            csv = df.to_csv(index=True)
            b64 = base64.b64encode(csv.encode()).decode()
            st.markdown(f'<a href="data:file/csv;base64,{b64}" download="backtest.csv">📥 Download CSV</a>', unsafe_allow_html=True)

# =======================
# 2️⃣ Learn & Quiz
# =======================
with tabs[1]:
    st.header("Learn & Test Your Knowledge")
    st.markdown("### 📘 What is a Stock?")
    st.write("A stock represents ownership in a company and entitles the holder to a portion of profits (dividends) and potential price appreciation.")

    st.markdown("### 📈 Moving Average Strategy")
    st.write("This strategy uses short-term and long-term averages to generate buy/sell signals when crossovers occur.")

    st.image(DEMO_CHART, caption="Strategy Example Chart", use_column_width=True)

    # ---- Quiz ----
    st.markdown("### 📝 Quiz")
    score = 0
    q1 = st.radio("1️⃣ Stocks represent:", ["Company ownership", "Bank debt", "Government bonds"], index=0)
    if q1=="Company ownership": score+=1
    q2 = st.radio("2️⃣ SMA50 > SMA200 signals:", ["Sell", "Buy", "No signal"], index=1)
    if q2=="Buy": score+=1
    q3 = st.radio("3️⃣ Diversification reduces:", ["Returns", "Risk", "Liquidity"], index=1)
    if q3=="Risk": score+=1

    if st.button("Submit Quiz"):
        st.success(f"Your score: {score}/3")

# =======================
# 3️⃣ AI Insights
# =======================
with tabs[2]:
    st.header("AI Insights 🤖")
    st.write("Simulated AI assistant to guide beginners based on last backtest results.")
    st.chat_message("assistant").markdown("💡 Hello! Based on your last strategy, consistent learning and small, diversified trades are recommended.")
    st.chat_input("Ask me about strategies...")
    st.info("Tip: Consistent learning beats quick profits. 📚")

# =======================
# 4️⃣ About
# =======================
with tabs[3]:
    st.header("About TradeLogic")
    st.write("""
Author: Fatima Ergasheva  
Mission: Empower youth worldwide to learn safe investing.  
Vision: Gamified learning + real data experimentation = smarter investors.
""")
    st.image(LOGO, width=200)