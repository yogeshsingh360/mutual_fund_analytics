import sys
import os
import subprocess
import sqlite3
import pandas as pd
import plotly.express as px
import streamlit as st
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "db" / "bluestock_mf.db"

def is_running_in_streamlit():
    try:
        from streamlit.runtime.scriptrunner import get_script_run_ctx
        if get_script_run_ctx() is not None:
            return True
    except Exception:
        pass
    return "STREAMLIT_RUNNING" in os.environ

def run_streamlit_app():
    st.set_page_config(
        page_title="Mutual Fund Analytics",
        layout="wide",
        initial_sidebar_state="expanded"
    )

    def auto_setup_db():
        if not DB_PATH.exists():
            sys.path.insert(0, str(BASE_DIR))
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

    try:
        df_funds, df_nav, df_tx, df_cat = load_data()
    except Exception as e:
        st.error(f"Error loading data: {e}")
        st.stop()

    st.title("Mutual Fund Analytics Dashboard")
    st.write("Bluestock Mutual Fund Analytics & Performance Suite")

    tab1, tab2, tab3, tab4 = st.tabs([
        "Market Overview", 
        "Fund Performance", 
        "Investor Transactions", 
        "Fund Search"
    ])

    # Tab 1: Market Overview
    with tab1:
        st.subheader("Industry Overview")
        
        col1, col2, col3, col4 = st.columns(4)
        total_aum = df_funds['aum_crore'].sum()
        total_funds = len(df_funds)
        total_tx = len(df_tx)
        avg_3yr = df_funds['return_3yr_pct'].mean()
        
        col1.metric("Total AUM", f"Rs. {total_aum:,.0f} Cr")
        col2.metric("Total Funds", f"{total_funds}")
        col3.metric("Total Transactions", f"{total_tx:,}")
        col4.metric("Avg 3-Yr CAGR", f"{avg_3yr:.2f}%")
        
        st.markdown("---")
        
        row1_col1, row1_col2 = st.columns([1.2, 1])
        
        with row1_col1:
            st.write("### Category Performance Summary")
            st.dataframe(
                df_cat.style.format({
                    'avg_1yr_return_pct': '{:.2f}%',
                    'avg_3yr_return_pct': '{:.2f}%',
                    'avg_expense_ratio_pct': '{:.2f}%',
                    'total_aum_crore': 'Rs. {:,.0f} Cr'
                })
            )
            
        with row1_col2:
            st.write("### AUM Distribution by Category")
            fig_pie = px.pie(
                df_cat, 
                names='category', 
                values='total_aum_crore', 
                hole=0.3
            )
            st.plotly_chart(fig_pie)

    # Tab 2: Fund Performance
    with tab2:
        st.subheader("Fund Price History")
        
        scheme_list = sorted(df_funds['scheme_name'].unique())
        selected_scheme = st.selectbox("Select a Mutual Fund Scheme:", scheme_list)
        
        fund_info = df_funds[df_funds['scheme_name'] == selected_scheme].iloc[0]
        amfi = fund_info['amfi_code']
        
        fc1, fc2, fc3, fc4, fc5 = st.columns(5)
        fc1.metric("1-Yr Return", f"{fund_info['return_1yr_pct']}%")
        fc2.metric("3-Yr Return", f"{fund_info['return_3yr_pct']}%")
        fc3.metric("Sharpe Ratio", f"{fund_info['sharpe_ratio']}")
        fc4.metric("Expense Ratio", f"{fund_info['expense_ratio_pct']}%")
        fc5.metric("AUM", f"Rs. {fund_info['aum_crore']:,.0f} Cr")
        
        df_scheme_nav = df_nav[df_nav['amfi_code'] == amfi].sort_values('nav_date')
        
        if not df_scheme_nav.empty:
            fig_nav = px.line(
                df_scheme_nav, 
                x='nav_date', 
                y='nav', 
                title=f"NAV History - {selected_scheme}",
                labels={'nav_date': 'Date', 'nav': 'NAV (INR)'}
            )
            st.plotly_chart(fig_nav)
        
        st.write("### All Funds Performance Table")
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
            .style.format({'1Y Return %': '{:.2f}%', '3Y Return %': '{:.2f}%', 'Expense %': '{:.2f}%', 'AUM (Cr)': 'Rs. {:,.0f}'})
        )

    # Tab 3: Investor Transactions
    with tab3:
        st.subheader("Investor Transactions")
        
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
                title="Top 10 States by Volume",
                labels={'total_amount': 'Total Investment (INR)', 'state': 'State'}
            )
            st.plotly_chart(fig_state)
            
        with tc2:
            st.write("### Transaction Type Breakdown")
            type_df = df_tx['transaction_type'].value_counts().reset_index()
            type_df.columns = ['transaction_type', 'count']
            
            fig_type = px.pie(
                type_df, 
                names='transaction_type', 
                values='count', 
                title="SIP vs Lumpsum vs Redemption"
            )
            st.plotly_chart(fig_type)
            
        st.write("### Sample Transactions")
        st.dataframe(df_tx.head(50))

    # Tab 4: Fund Search
    with tab4:
        st.subheader("Fund Search & Filter")
        st.write("Filter funds by category, return, and expense ratio:")
        
        rc1, rc2, rc3 = st.columns(3)
        
        with rc1:
            selected_cat = st.selectbox("Category:", ["All"] + list(df_funds['category_name'].unique()))
        with rc2:
            min_return = st.slider("Min 3-Yr Return (%)", min_value=0.0, max_value=30.0, value=10.0, step=1.0)
        with rc3:
            max_expense = st.slider("Max Expense Ratio (%)", min_value=0.1, max_value=2.5, value=1.5, step=0.1)
            
        filtered_df = df_funds.copy()
        if selected_cat != "All":
            filtered_df = filtered_df[filtered_df['category_name'] == selected_cat]
            
        filtered_df = filtered_df[
            (filtered_df['return_3yr_pct'] >= min_return) & 
            (filtered_df['expense_ratio_pct'] <= max_expense)
        ].sort_values('return_3yr_pct', ascending=False)
        
        st.write(f"Matching Funds ({len(filtered_df)} found):")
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
                .style.format({'3Y Return %': '{:.2f}%', 'Expense %': '{:.2f}%', 'AUM (Cr)': 'Rs. {:,.0f}'})
            )
        else:
            st.info("No funds matched your filter criteria.")

if __name__ == "__main__":
    if is_running_in_streamlit():
        run_streamlit_app()
    else:
        print("Launching Streamlit Dashboard...")
        env = os.environ.copy()
        env["STREAMLIT_RUNNING"] = "1"
        try:
            subprocess.run([sys.executable, "-m", "streamlit", "run", str(Path(__file__).resolve())], env=env)
        except KeyboardInterrupt:
            print("Dashboard stopped.")
