"""
Bluestock Fintech - Mutual Fund Analytics Platform
Interactive BI Dashboard Application (Multi-Page Executive Suite)
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import sqlite3
from pathlib import Path

# Streamlit Page Config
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
        color: #0d233a;
        margin-bottom: 0px;
    }
    .sub-header {
        font-size: 1.1rem;
        color: #4a5568;
        margin-bottom: 25px;
    }
    .kpi-card {
        background-color: #ffffff;
        border-radius: 10px;
        padding: 15px 20px;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.08);
        border-left: 5px solid #1f77b4;
        margin-bottom: 15px;
    }
    .kpi-title {
        font-size: 0.85rem;
        color: #718096;
        text-transform: uppercase;
        font-weight: 600;
    }
    .kpi-value {
        font-size: 1.8rem;
        font-weight: 700;
        color: #1a202c;
    }
    .kpi-sub {
        font-size: 0.8rem;
        color: #38a169;
        font-weight: 500;
    }
</style>
""", unsafe_allow_html=True)

def get_base_dir() -> Path:
    """Dynamically determine project root directory for Streamlit Cloud and local runs."""
    curr = Path(__file__).resolve().parent
    if (curr / "db").exists() or (curr / "data").exists():
        return curr
    if (curr.parent / "db").exists() or (curr.parent / "data").exists():
        return curr.parent
    return curr

BASE_DIR = get_base_dir()
DB_PATH = BASE_DIR / "db" / "bluestock_mf.db"
PROCESSED_DIR = BASE_DIR / "data" / "processed"

def ensure_pipeline_executed():
    """Run ETL and metrics computation if database or processed datasets are missing."""
    scorecard_file = PROCESSED_DIR / "fund_scorecard.csv"
    if not DB_PATH.exists() or not scorecard_file.exists():
        import subprocess
        import sys
        etl_script = BASE_DIR / "scripts" / "etl_pipeline.py"
        metrics_script = BASE_DIR / "scripts" / "compute_metrics.py"
        if etl_script.exists():
            subprocess.run([sys.executable, str(etl_script)], cwd=str(BASE_DIR), check=True)
        if metrics_script.exists():
            subprocess.run([sys.executable, str(metrics_script)], cwd=str(BASE_DIR), check=True)

@st.cache_data
def load_data():
    ensure_pipeline_executed()
    conn = sqlite3.connect(DB_PATH)
    funds = pd.read_sql_query("SELECT * FROM dim_fund", conn)
    nav = pd.read_sql_query("SELECT * FROM fact_nav", conn)
    tx = pd.read_sql_query("SELECT * FROM fact_transactions", conn)
    perf = pd.read_sql_query("SELECT * FROM fact_performance", conn)
    aum = pd.read_sql_query("SELECT * FROM fact_aum", conn)
    sip = pd.read_sql_query("SELECT * FROM fact_sip_industry", conn)
    cat = pd.read_sql_query("SELECT * FROM fact_category_inflow", conn)
    bm = pd.read_sql_query("SELECT * FROM fact_benchmark", conn)
    conn.close()
    
    scorecard = pd.read_csv(PROCESSED_DIR / "fund_scorecard.csv") if (PROCESSED_DIR / "fund_scorecard.csv").exists() else perf
    return funds, nav, tx, perf, aum, sip, cat, bm, scorecard

funds_df, nav_df, tx_df, perf_df, aum_df, sip_df, cat_df, bm_df, scorecard_df = load_data()

# Sidebar Navigation
st.sidebar.image("https://img.icons8.com/color/96/bullish.png", width=60)
st.sidebar.title("Bluestock Fintech")
st.sidebar.caption("Mutual Fund Analytics Platform v1.0")

menu = st.sidebar.radio(
    "Navigation Pages:",
    ["📊 1. Industry Overview", "🎯 2. Fund Performance & Scorecard", "👥 3. Investor Demographics", "📈 4. SIP & Market Trends"]
)

# -------------------------------------------------------------
# PAGE 1: INDUSTRY OVERVIEW
# -------------------------------------------------------------
if menu == "📊 1. Industry Overview":
    st.markdown('<div class="main-header">Mutual Fund Industry Overview</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Executive macroeconomic dashboard covering India\'s Rs. 81 Lakh Crore Mutual Fund ecosystem</div>', unsafe_allow_html=True)
    
    # KPI Row
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown("""
        <div class="kpi-card">
            <div class="kpi-title">Total Industry AUM</div>
            <div class="kpi-value">₹81.0 L Cr</div>
            <div class="kpi-sub">▲ +18.4% YoY Growth</div>
        </div>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown("""
        <div class="kpi-card" style="border-left-color: #2ca02c;">
            <div class="kpi-title">Monthly SIP Inflow</div>
            <div class="kpi-value">₹31,002 Cr</div>
            <div class="kpi-sub">▲ All-time high (Dec 2025)</div>
        </div>
        """, unsafe_allow_html=True)
    with col3:
        st.markdown("""
        <div class="kpi-card" style="border-left-color: #9467bd;">
            <div class="kpi-title">Total Investor Folios</div>
            <div class="kpi-value">26.12 Cr</div>
            <div class="kpi-sub">▲ 9.35 Cr Active SIPs</div>
        </div>
        """, unsafe_allow_html=True)
    with col4:
        st.markdown("""
        <div class="kpi-card" style="border-left-color: #ff7f0e;">
            <div class="kpi-title">Tracked Schemes</div>
            <div class="kpi-value">1,908</div>
            <div class="kpi-sub">Top 40 Bluechip Analyzed</div>
        </div>
        """, unsafe_allow_html=True)

    # Filters
    st.markdown("### Interactive Filters")
    fcol1, fcol2 = st.columns(2)
    with fcol1:
        selected_amcs = st.multiselect("Select Fund Houses:", options=aum_df['fund_house'].unique(), default=aum_df['fund_house'].unique()[:5])
    with fcol2:
        year_filter = st.selectbox("Select Year:", ["All", "2025", "2024", "2023", "2022"])
        
    filtered_aum = aum_df.copy()
    if selected_amcs:
        filtered_aum = filtered_aum[filtered_aum['fund_house'].isin(selected_amcs)]
    if year_filter != "All":
        filtered_aum = filtered_aum[filtered_aum['date'].str.startswith(year_filter)]

    # Charts Row
    r1_col1, r1_col2 = st.columns([6, 4])
    with r1_col1:
        st.subheader("Industry AUM Growth by AMC (Rs. Lakh Crore)")
        fig_aum = px.bar(
            filtered_aum.sort_values('date'),
            x="fund_house", y="aum_lakh_crore", color="date", barmode="group",
            labels={"aum_lakh_crore": "AUM (Rs. Lakh Cr)", "fund_house": "Fund House"}
        )
        st.plotly_chart(fig_aum, use_container_width=True)

    with r1_col2:
        st.subheader("Market Share of Top AMCs (2025)")
        latest_aum = aum_df[aum_df['date'] == aum_df['date'].max()].sort_values('aum_lakh_crore', ascending=False)
        fig_pie = px.pie(latest_aum, names="fund_house", values="aum_lakh_crore", hole=0.4, color_discrete_sequence=px.colors.qualitative.Prism)
        st.plotly_chart(fig_pie, use_container_width=True)

# -------------------------------------------------------------
# PAGE 2: FUND PERFORMANCE & SCORECARD
# -------------------------------------------------------------
elif menu == "🎯 2. Fund Performance & Scorecard":
    st.markdown('<div class="main-header">Fund Performance & Scoring Model</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Multi-factor performance rankings, risk-adjusted returns, and benchmark alpha</div>', unsafe_allow_html=True)

    # Slicers
    scol1, scol2, scol3 = st.columns(3)
    with scol1:
        cat_select = st.selectbox("Category Filter:", ["All"] + list(scorecard_df['sub_category'].unique()))
    with scol2:
        plan_select = st.selectbox("Plan Type:", ["All", "Direct", "Regular"])
    with scol3:
        sort_by = st.selectbox("Rank By:", ["composite_score", "cagr_3yr_pct", "sharpe_ratio", "alpha", "expense_ratio_pct"])

    filtered_score = scorecard_df.copy()
    if cat_select != "All":
        filtered_score = filtered_score[filtered_score['sub_category'] == cat_select]
    if plan_select != "All":
        filtered_score = filtered_score[filtered_score['plan'] == plan_select]
    filtered_score = filtered_score.sort_values(sort_by, ascending=(sort_by == "expense_ratio_pct" if "expense" in sort_by else False))

    col1, col2 = st.columns([6, 4])
    with col1:
        st.subheader("Risk vs. Return Profile (Bubble = Score)")
        fig_scatter = px.scatter(
            filtered_score,
            x="std_dev_ann_pct", y="cagr_3yr_pct", size="composite_score", color="sub_category",
            hover_name="scheme_name", hover_data=["sharpe_ratio", "alpha", "expense_ratio_pct"],
            labels={"std_dev_ann_pct": "Annual Volatility / Risk (%)", "cagr_3yr_pct": "3-Yr CAGR (%)"}
        )
        st.plotly_chart(fig_scatter, use_container_width=True)

    with col2:
        st.subheader("NAV vs Benchmark Comparison")
        selected_scheme = st.selectbox("Select Scheme to Compare:", options=filtered_score['scheme_name'].unique())
        if selected_scheme:
            target_amfi = filtered_score[filtered_score['scheme_name'] == selected_scheme]['amfi_code'].values[0]
            scheme_nav = nav_df[nav_df['amfi_code'] == str(target_amfi)].sort_values('nav_date')
            bm_nav = bm_df[bm_df['index_name'] == 'NIFTY100'].sort_values('date')
            
            fig_cmp = go.Figure()
            if not scheme_nav.empty:
                norm_f = (scheme_nav['nav'] / scheme_nav['nav'].iloc[0]) * 100
                fig_cmp.add_trace(go.Scatter(x=scheme_nav['nav_date'], y=norm_f, name=selected_scheme[:25], line=dict(color='#1f77b4', width=2.5)))
            if not bm_nav.empty:
                norm_b = (bm_nav['close_value'] / bm_nav['close_value'].iloc[0]) * 100
                fig_cmp.add_trace(go.Scatter(x=bm_nav['date'], y=norm_b, name="NIFTY 100 Index", line=dict(color='#7f7f7f', dash='dash')))
            fig_cmp.update_layout(xaxis_title="Date", yaxis_title="Indexed Growth (100 Base)")
            st.plotly_chart(fig_cmp, use_container_width=True)

    st.subheader("Bluestock Fund Scorecard Table")
    display_cols = ['amfi_code', 'scheme_name', 'fund_house', 'sub_category', 'plan', 'cagr_3yr_pct', 'sharpe_ratio', 'alpha', 'expense_ratio_pct', 'max_drawdown_pct', 'composite_score']
    st.dataframe(filtered_score[[c for c in display_cols if c in filtered_score.columns]], use_container_width=True)

# -------------------------------------------------------------
# PAGE 3: INVESTOR DEMOGRAPHICS
# -------------------------------------------------------------
elif menu == "👥 3. Investor Demographics":
    st.markdown('<div class="main-header">Investor Demographics & Behavioral Analytics</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Demographic segmentation of 5,000 retail investors across 12 Indian states</div>', unsafe_allow_html=True)

    # Slicers
    dcol1, dcol2, dcol3 = st.columns(3)
    with dcol1:
        tier_filter = st.selectbox("City Tier:", ["All", "T30", "B30"])
    with dcol2:
        state_filter = st.selectbox("State:", ["All"] + sorted(list(tx_df['state'].unique())))
    with dcol3:
        gender_filter = st.selectbox("Gender:", ["All", "Male", "Female"])

    tx_filtered = tx_df.copy()
    if tier_filter != "All":
        tx_filtered = tx_filtered[tx_filtered['city_tier'] == tier_filter]
    if state_filter != "All":
        tx_filtered = tx_filtered[tx_filtered['state'] == state_filter]
    if gender_filter != "All":
        tx_filtered = tx_filtered[tx_filtered['gender'] == gender_filter]

    icol1, icol2 = st.columns(2)
    with icol1:
        st.subheader("Transaction Volume by State (Rs. Cr)")
        state_agg = tx_filtered.groupby('state')['amount_inr'].sum().reset_index()
        state_agg['amount_cr'] = (state_agg['amount_inr'] / 1e7).round(2)
        fig_state = px.bar(state_agg.sort_values('amount_cr', ascending=True), x="amount_cr", y="state", orientation='h', color="amount_cr", color_continuous_scale="Blues")
        st.plotly_chart(fig_state, use_container_width=True)

    with icol2:
        st.subheader("SIP vs Lumpsum vs Redemption Split")
        type_agg = tx_filtered.groupby('transaction_type')['amount_inr'].sum().reset_index()
        fig_type = px.pie(type_agg, names="transaction_type", values="amount_inr", hole=0.45, color_discrete_sequence=px.colors.qualitative.Safe)
        st.plotly_chart(fig_type, use_container_width=True)

    jcol1, jcol2 = st.columns(2)
    with jcol1:
        st.subheader("SIP Amount by Age Bracket")
        sip_only = tx_filtered[tx_filtered['transaction_type'].isin(['SIP', 'Sip'])]
        fig_age = px.box(sip_only, x="age_group", y="amount_inr", color="age_group", points=False)
        st.plotly_chart(fig_age, use_container_width=True)

    with jcol2:
        st.subheader("Payment Mode Preference")
        pay_agg = tx_filtered['payment_mode'].value_counts().reset_index()
        fig_pay = px.bar(pay_agg, x="payment_mode", y="count", color="payment_mode", labels={"payment_mode": "Payment Mode", "count": "Transactions"})
        st.plotly_chart(fig_pay, use_container_width=True)

# -------------------------------------------------------------
# PAGE 4: SIP & MARKET TRENDS
# -------------------------------------------------------------
elif menu == "📈 4. SIP & Market Trends":
    st.markdown('<div class="main-header">SIP Growth & Category Inflows</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Macroeconomic trends, monthly category flows, and benchmark index movements</div>', unsafe_allow_html=True)

    tcol1, tcol2 = st.columns(2)
    with tcol1:
        st.subheader("Dual Axis: Monthly SIP Inflows vs NIFTY 50 Index")
        nifty = bm_df[bm_df['index_name'] == 'NIFTY50'].copy()
        nifty['month'] = pd.to_datetime(nifty['date']).dt.strftime('%Y-%m')
        nifty_monthly = nifty.groupby('month')['close_value'].mean().reset_index()
        
        merged_sip = sip_df.merge(nifty_monthly, on='month')
        
        fig_dual = go.Figure()
        fig_dual.add_trace(go.Bar(x=merged_sip['month'], y=merged_sip['sip_inflow_crore'], name="SIP Inflow (Rs. Cr)", marker_color="#1f77b4", opacity=0.7))
        fig_dual.add_trace(go.Scatter(x=merged_sip['month'], y=merged_sip['close_value'], name="NIFTY 50 Close", yaxis="y2", line=dict(color="#d62728", width=3)))
        
        fig_dual.update_layout(
            yaxis=dict(title="SIP Inflow (Rs. Cr)"),
            yaxis2=dict(title="NIFTY 50 Index", overlaying="y", side="right"),
            xaxis=dict(title="Month"),
            legend=dict(x=0.01, y=0.99)
        )
        st.plotly_chart(fig_dual, use_container_width=True)

    with tcol2:
        st.subheader("Category Net Inflow Breakdown (FY2024-25)")
        fig_cat_bar = px.bar(
            cat_df.groupby('category')['net_inflow_crore'].sum().reset_index().sort_values('net_inflow_crore', ascending=False),
            x="category", y="net_inflow_crore", color="category",
            labels={"net_inflow_crore": "Total Net Inflow (Rs. Cr)", "category": "Category"}
        )
        st.plotly_chart(fig_cat_bar, use_container_width=True)

    st.subheader("Monthly Category Inflow Matrix Heatmap")
    piv = cat_df.pivot(index="category", columns="month", values="net_inflow_crore").fillna(0)
    fig_heat = px.imshow(piv, labels=dict(x="Month", y="Fund Category", color="Net Inflow (Rs. Cr)"), color_continuous_scale="Viridis", aspect="auto")
    st.plotly_chart(fig_heat, use_container_width=True)
