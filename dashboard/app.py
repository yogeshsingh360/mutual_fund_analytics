"""
Bluestock Fintech - Mutual Fund Analytics Platform
Beginner-to-Intermediate BI Dashboard Application
Built with Streamlit & Plotly
"""

import sqlite3
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from pathlib import Path

# Streamlit Page Configuration
st.set_page_config(
    page_title="Bluestock Fintech | Mutual Fund Analytics",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Styling (Bluestock Theme)
st.markdown("""
<style>
    .main-header {
        font-size: 2.2rem;
        font-weight: 700;
        color: #0f172a;
        margin-bottom: 0px;
    }
    .sub-header {
        font-size: 1.05rem;
        color: #475569;
        margin-bottom: 20px;
    }
    .metric-card {
        background: linear-gradient(135deg, #ffffff 0%, #f8fafc 100%);
        border: 1px solid #e2e8f0;
        border-radius: 12px;
        padding: 16px 20px;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05);
    }
    .metric-title {
        font-size: 0.85rem;
        color: #64748b;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    .metric-value {
        font-size: 1.8rem;
        font-weight: 700;
        color: #1e293b;
        margin-top: 4px;
    }
    .metric-subtitle {
        font-size: 0.8rem;
        color: #10b981;
        font-weight: 500;
    }
</style>
""", unsafe_allow_html=True)

def get_base_dir() -> Path:
    curr = Path(__file__).resolve().parent
    if (curr / "db").exists() or (curr / "data").exists():
        return curr
    if (curr.parent / "db").exists() or (curr.parent / "data").exists():
        return curr.parent
    return curr

BASE_DIR = get_base_dir()
DB_PATH = BASE_DIR / "db" / "bluestock_mf.db"

def auto_setup_db():
    if not DB_PATH.exists():
        import sys
        scripts_dir = BASE_DIR / "scripts"
        sys.path.insert(0, str(scripts_dir))
        from clean_data import clean_and_build_database
        clean_and_build_database()

@st.cache_data
def load_data():
    auto_setup_db()
    conn = sqlite3.connect(DB_PATH)
    
    funds = pd.read_sql_query("SELECT * FROM funds", conn)
    nav = pd.read_sql_query("SELECT * FROM nav_history", conn)
    tx = pd.read_sql_query("SELECT * FROM investor_transactions", conn)
    cat_summary = pd.read_sql_query("SELECT * FROM category_summary", conn)
    
    conn.close()
    return funds, nav, tx, cat_summary

# Load datasets
try:
    df_funds, df_nav, df_tx, df_cat = load_data()
except Exception as e:
    st.error(f"Error loading datasets: {e}")
    st.stop()

# Header
st.markdown('<div class="main-header">📊 Bluestock Fintech — Mutual Fund Analytics</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">Beginner-Friendly WealthTech Dashboard & Mutual Fund Performance Insights</div>', unsafe_allow_html=True)

# Navigation Tabs
tab1, tab2, tab3, tab4 = st.tabs([
    "📊 Market Overview", 
    "📈 Fund Performance & NAV", 
    "💳 Investor Transactions", 
    "💡 Smart Fund Finder"
])

# =========================================================
# TAB 1: MARKET & CATEGORY OVERVIEW
# =========================================================
with tab1:
    st.subheader("Industry & Category Overview")
    
    # KPI Row
    col1, col2, col3, col4 = st.columns(4)
    
    total_aum = df_funds['aum_crore'].sum()
    total_funds = len(df_funds)
    total_tx = len(df_tx)
    avg_3yr = df_funds['return_3yr_pct'].mean()
    
    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">Total Tracked AUM</div>
            <div class="metric-value">₹{total_aum:,.0f} Cr</div>
            <div class="metric-subtitle">Across 40 Schemes</div>
        </div>
        """, unsafe_allow_html=True)
        
    with col2:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">Tracked Mutual Funds</div>
            <div class="metric-value">{total_funds} Funds</div>
            <div class="metric-subtitle">Top AMC Schemes</div>
        </div>
        """, unsafe_allow_html=True)
        
    with col3:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">Investor Transactions</div>
            <div class="metric-value">{total_tx:,}</div>
            <div class="metric-subtitle">SIP & Lumpsum</div>
        </div>
        """, unsafe_allow_html=True)
        
    with col4:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">Avg 3-Year CAGR</div>
            <div class="metric-value">{avg_3yr:.2f}%</div>
            <div class="metric-subtitle">Industry Average</div>
        </div>
        """, unsafe_allow_html=True)
        
    st.markdown("---")
    
    row1_col1, row1_col2 = st.columns([1.2, 1])
    
    with row1_col1:
        st.write("### Category Performance Summary")
        st.dataframe(
            df_cat.style.format({
                'avg_1yr_return_pct': '{:.2f}%',
                'avg_3yr_return_pct': '{:.2f}%',
                'avg_expense_ratio_pct': '{:.2f}%',
                'total_aum_crore': '₹{:,.0f} Cr'
            })
        )
        
    with row1_col2:
        st.write("### AUM Distribution by Category")
        fig_pie = px.pie(
            df_cat, 
            names='category', 
            values='total_aum_crore', 
            hole=0.4,
            color_discrete_sequence=px.colors.qualitative.Pastel
        )
        fig_pie.update_layout(margin=dict(t=20, b=20, l=20, r=20))
        st.plotly_chart(fig_pie)

# =========================================================
# TAB 2: FUND PERFORMANCE & NAV HISTORY
# =========================================================
with tab2:
    st.subheader("Fund Trajectory & Price History")
    
    # Select fund
    scheme_list = sorted(df_funds['scheme_name'].unique())
    selected_scheme = st.selectbox("Select a Mutual Fund Scheme:", scheme_list)
    
    fund_info = df_funds[df_funds['scheme_name'] == selected_scheme].iloc[0]
    amfi = fund_info['amfi_code']
    
    # Fund detail cards
    fc1, fc2, fc3, fc4, fc5 = st.columns(5)
    fc1.metric("1-Yr Return", f"{fund_info['return_1yr_pct']}%")
    fc2.metric("3-Yr Return", f"{fund_info['return_3yr_pct']}%")
    fc3.metric("Sharpe Ratio", f"{fund_info['sharpe_ratio']}")
    fc4.metric("Expense Ratio", f"{fund_info['expense_ratio_pct']}%")
    fc5.metric("AUM", f"₹{fund_info['aum_crore']:,.0f} Cr")
    
    # NAV Chart
    df_scheme_nav = df_nav[df_nav['amfi_code'] == amfi].sort_values('nav_date')
    
    if not df_scheme_nav.empty:
        fig_nav = px.line(
            df_scheme_nav, 
            x='nav_date', 
            y='nav', 
            title=f"NAV History — {selected_scheme}",
            labels={'nav_date': 'Date', 'nav': 'Net Asset Value (INR)'}
        )
        fig_nav.update_traces(line_color='#2563eb', line_width=2)
        fig_nav.update_layout(template="plotly_white", height=400)
        st.plotly_chart(fig_nav)
    
    st.write("### All Funds Comparison Master Table")
    st.dataframe(
        df_funds[['scheme_name', 'fund_house', 'category_name', 'plan', 'return_1yr_pct', 'return_3yr_pct', 'sharpe_ratio', 'expense_ratio_pct', 'aum_crore']]
        .rename(columns={
            'scheme_name': 'Scheme Name',
            'fund_house': 'AMC',
            'category_name': 'Category',
            'return_1yr_pct': '1Y Return %',
            'return_3yr_pct': '3Y Return %',
            'sharpe_ratio': 'Sharpe',
            'expense_ratio_pct': 'Expense %',
            'aum_crore': 'AUM (Cr)'
        })
        .style.format({'1Y Return %': '{:.2f}%', '3Y Return %': '{:.2f}%', 'Expense %': '{:.2f}%', 'AUM (Cr)': '₹{:,.0f}'})
    )

# =========================================================
# TAB 3: INVESTOR TRANSACTIONS & SIP ANALYTICS
# =========================================================
with tab3:
    st.subheader("Retail Investor Transaction Analytics")
    
    tc1, tc2 = st.columns(2)
    
    with tc1:
        st.write("### Transactions by State")
        state_df = df_tx.groupby('state').agg(
            total_amount=('amount_inr', 'sum'),
            tx_count=('tx_id', 'count')
        ).reset_index().sort_values('total_amount', ascending=False)
        
        fig_state = px.bar(
            state_df.head(10), 
            x='state', 
            y='total_amount', 
            title="Top 10 States by Investment Volume (INR)",
            labels={'total_amount': 'Total Investment (INR)', 'state': 'State'},
            color='total_amount',
            color_continuous_scale='Viridis'
        )
        fig_state.update_layout(template="plotly_white")
        st.plotly_chart(fig_state)
        
    with tc2:
        st.write("### Transaction Type Share")
        type_df = df_tx['transaction_type'].value_counts().reset_index()
        type_df.columns = ['transaction_type', 'count']
        
        fig_type = px.pie(
            type_df, 
            names='transaction_type', 
            values='count', 
            title="SIP vs Lumpsum vs Redemption",
            hole=0.3
        )
        st.plotly_chart(fig_type)
        
    st.write("### Sample Investor Transactions Log")
    st.dataframe(df_tx.head(50))

# =========================================================
# TAB 4: SMART FUND FINDER
# =========================================================
with tab4:
    st.subheader("Smart Mutual Fund Recommendation Tool")
    st.write("Filter and find top mutual funds based on your investment preferences:")
    
    rc1, rc2, rc3 = st.columns(3)
    
    with rc1:
        selected_cat = st.selectbox("Select Category Preference:", ["All"] + list(df_funds['category_name'].unique()))
    with rc2:
        min_return = st.slider("Minimum 3-Yr Return (%)", min_value=0.0, max_value=30.0, value=10.0, step=1.0)
    with rc3:
        max_expense = st.slider("Maximum Expense Ratio (%)", min_value=0.1, max_value=2.5, value=1.5, step=0.1)
        
    filtered_df = df_funds.copy()
    if selected_cat != "All":
        filtered_df = filtered_df[filtered_df['category_name'] == selected_cat]
        
    filtered_df = filtered_df[
        (filtered_df['return_3yr_pct'] >= min_return) & 
        (filtered_df['expense_ratio_pct'] <= max_expense)
    ].sort_values('return_3yr_pct', ascending=False)
    
    st.write(f"### Found {len(filtered_df)} Matching Funds:")
    if not filtered_df.empty:
        st.dataframe(
            filtered_df[['scheme_name', 'fund_house', 'category_name', 'plan', 'return_3yr_pct', 'expense_ratio_pct', 'sharpe_ratio', 'aum_crore']]
            .rename(columns={
                'scheme_name': 'Scheme Name',
                'fund_house': 'AMC',
                'category_name': 'Category',
                'return_3yr_pct': '3Y Return %',
                'expense_ratio_pct': 'Expense %',
                'sharpe_ratio': 'Sharpe',
                'aum_crore': 'AUM (Cr)'
            })
            .style.format({'3Y Return %': '{:.2f}%', 'Expense %': '{:.2f}%', 'AUM (Cr)': '₹{:,.0f}'})
        )
    else:
        st.info("No funds matched your filter criteria. Try lowering the return expectation or increasing max expense ratio.")
