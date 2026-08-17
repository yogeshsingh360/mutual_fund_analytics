"""
Bluestock Fintech - Mutual Fund Analytics Platform
Generate Professional 12-Slide PowerPoint Presentation (python-pptx)
"""

from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

BASE_DIR = Path(__file__).resolve().parent.parent
REPORTS_DIR = BASE_DIR / "reports"
CHARTS_DIR = REPORTS_DIR / "charts"
SCREENSHOTS_DIR = BASE_DIR / "dashboard" / "screenshots"
PPTX_OUT = REPORTS_DIR / "Presentation.pptx"

def create_presentation():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    
    # Colors
    c_navy = RGBColor(13, 35, 58)      # #0d233a
    c_blue = RGBColor(31, 119, 180)    # #1f77b4
    c_dark = RGBColor(45, 55, 72)      # #2d3748
    c_gray = RGBColor(113, 128, 150)   # #718096
    c_white = RGBColor(255, 255, 255)
    c_light_bg = RGBColor(247, 250, 252) # #f7fafc
    c_gold = RGBColor(217, 119, 6)

    blank_layout = prs.slide_layouts[6]

    def add_header(slide, title_text, category_text="BLUESTOCK FINTECH"):
        # Header background banner
        header_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.4), Inches(11.7), Inches(0.9))
        tf = header_box.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        
        p_cat = tf.paragraphs[0]
        p_cat.text = category_text.upper()
        p_cat.font.size = Pt(10)
        p_cat.font.bold = True
        p_cat.font.color.rgb = c_blue
        
        p_title = tf.add_paragraph()
        p_title.text = title_text
        p_title.font.size = Pt(22)
        p_title.font.bold = True
        p_title.font.color.rgb = c_navy

    def add_card(slide, left, top, width, height, title, content_bullets, bg_color=c_light_bg):
        shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
        shape.fill.solid()
        shape.fill.fore_color.rgb = bg_color
        shape.line.color.rgb = RGBColor(226, 232, 240)
        shape.line.width = Pt(1)
        
        tx = slide.shapes.add_textbox(left + Inches(0.2), top + Inches(0.2), width - Inches(0.4), height - Inches(0.4))
        tf = tx.text_frame
        tf.word_wrap = True
        
        p_t = tf.paragraphs[0]
        p_t.text = title
        p_t.font.size = Pt(14)
        p_t.font.bold = True
        p_t.font.color.rgb = c_navy
        p_t.space_after = Pt(10)
        
        for bullet in content_bullets:
            p_b = tf.add_paragraph()
            p_b.text = "• " + bullet
            p_b.font.size = Pt(11)
            p_b.font.color.rgb = c_dark
            p_b.space_after = Pt(6)

    # -------------------------------------------------------------
    # SLIDE 1: TITLE SLIDE
    # -------------------------------------------------------------
    s1 = prs.slides.add_slide(blank_layout)
    bg1 = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
    bg1.fill.solid()
    bg1.fill.fore_color.rgb = c_navy
    bg1.line.fill.background()
    
    t_box = s1.shapes.add_textbox(Inches(1.0), Inches(1.8), Inches(11.3), Inches(3.5))
    tf1 = t_box.text_frame
    tf1.word_wrap = True
    
    p0 = tf1.paragraphs[0]
    p0.text = "BLUESTOCK FINTECH — CAPSTONE PROJECT"
    p0.font.size = Pt(14)
    p0.font.bold = True
    p0.font.color.rgb = c_blue
    p0.space_after = Pt(10)
    
    p1 = tf1.add_paragraph()
    p1.text = "Mutual Fund Analytics Platform"
    p1.font.size = Pt(36)
    p1.font.bold = True
    p1.font.color.rgb = c_white
    p1.space_after = Pt(12)
    
    p2 = tf1.add_paragraph()
    p2.text = "End-to-End Data Engineering, Quantitative Risk Engine & Interactive BI Intelligence"
    p2.font.size = Pt(18)
    p2.font.color.rgb = RGBColor(203, 213, 224)
    p2.space_after = Pt(30)
    
    p3 = tf1.add_paragraph()
    p3.text = "Author: Data Analytics & Engineering Team  |  Date: June 2026  |  Production v1.0"
    p3.font.size = Pt(12)
    p3.font.color.rgb = c_gold

    # -------------------------------------------------------------
    # SLIDE 2: PROBLEM & OBJECTIVES
    # -------------------------------------------------------------
    s2 = prs.slides.add_slide(blank_layout)
    add_header(s2, "Business Context, Problem Statement & Objectives")
    
    add_card(s2, Inches(0.8), Inches(1.5), Inches(5.6), Inches(5.3), "The Industry Challenge", [
        "Data Fragmentation: NAV, portfolio, and AUM data scattered across TXT, HTML, and PDF reports.",
        "Performance Comparison Gap: Retail investors rely on raw trailing returns without risk adjustment.",
        "Lack of Benchmark Transparency: Difficulty quantifying true active manager alpha over NIFTY indices.",
        "Demographic Blindspots: Limited visibility into Tier 2/3 (B30) growth and investor SIP attrition risks."
    ])
    
    add_card(s2, Inches(6.8), Inches(1.5), Inches(5.6), Inches(5.3), "Core Project Objectives", [
        "O1: Ingest 10 mutual fund datasets (87K+ records) & integrate live mfapi.in API.",
        "O2: Design a 5-table Star Schema SQLite database with query indexing.",
        "O3: Execute comprehensive EDA with 15+ publication-quality charts.",
        "O4: Compute exact MPT risk metrics (Sharpe, Sortino, Alpha, Beta, Max DD, VaR).",
        "O5: Deliver a multi-factor Composite Fund Scorecard and 4-page BI Dashboard."
    ])

    # -------------------------------------------------------------
    # SLIDE 3: DATA SOURCES & SCOPE
    # -------------------------------------------------------------
    s3 = prs.slides.add_slide(blank_layout)
    add_header(s3, "Data Sources, Scope & Authenticity")
    
    add_card(s3, Inches(0.8), Inches(1.5), Inches(3.6), Inches(5.3), "Primary Sources", [
        "AMFI India Official NAV & Monthly Notes",
        "mfapi.in Live Open REST API",
        "NSE India Historical Bhavcopy",
        "BSE India Historical Index Feeds",
        "Cafemutual & Business Standard Industry Milestones"
    ])
    add_card(s3, Inches(4.8), Inches(1.5), Inches(3.6), Inches(5.3), "Dataset Inventory", [
        "01_fund_master: 40 schemes",
        "02_nav_history: ~46,000 rows (4.5 yrs)",
        "03_aum_by_fund_house: 90 quarters",
        "04_monthly_sip_inflows: 48 months",
        "08_investor_transactions: 32,778 rows",
        "09_portfolio_holdings: 322 stocks"
    ])
    add_card(s3, Inches(8.8), Inches(1.5), Inches(3.6), Inches(5.3), "Macro Realities (Dec '25)", [
        "Total Industry AUM: Rs. 81 Lakh Crore",
        "Monthly SIP Inflows: Rs. 31,002 Crore",
        "Total Investor Folios: 26.12 Crore",
        "Active SIP Accounts: 9.35 Crore",
        "SBI Mutual Fund AUM: Rs. 12.50 Lakh Cr",
        "HDFC & ICICI Pru AUM: > Rs. 9.3L Cr each"
    ])

    # -------------------------------------------------------------
    # SLIDE 4: SYSTEM ARCHITECTURE & STAR SCHEMA
    # -------------------------------------------------------------
    s4 = prs.slides.add_slide(blank_layout)
    add_header(s4, "System Architecture & Normalised Star Schema")
    
    add_card(s4, Inches(0.8), Inches(1.5), Inches(5.6), Inches(5.3), "5-Layer Data Engineering Pipeline", [
        "1. Extraction: Ingests raw CSV feeds & connects to mfapi.in REST endpoint.",
        "2. Transformation: Imputes weekend holiday gaps via forward-fill, normalizes AMFI codes, calculates daily return vectors.",
        "3. Loading: Ingests clean datasets into SQLite Star Schema.",
        "4. Analytics Engine: Computes MPT risk formulas, OLS regressions, and cohort statistics.",
        "5. BI Presentation: Multi-page Streamlit & Power BI dashboards, automated PDF report generation."
    ])
    add_card(s4, Inches(6.8), Inches(1.5), Inches(5.6), Inches(5.3), "Star Schema Architecture (bluestock_mf.db)", [
        "Dimension Tables: dim_fund (40 rows, PK: amfi_code), dim_date (2,373 rows, PK: date_id).",
        "Fact Tables: fact_nav (46,000 rows), fact_transactions (32,778 rows), fact_performance (40 rows), fact_portfolio (322 rows), fact_aum (90 rows), fact_sip_industry (48 rows).",
        "Indexing: B-tree indices created on (amfi_code, nav_date), state, and date for sub-millisecond query latency."
    ])

    # -------------------------------------------------------------
    # SLIDE 5: EDA HIGHLIGHTS - INDUSTRY AUM & SIP INFLOWS
    # -------------------------------------------------------------
    s5 = prs.slides.add_slide(blank_layout)
    add_header(s5, "EDA Highlights: Macro Industry AUM & SIP Inflows")
    
    if (CHARTS_DIR / "chart_02_aum_growth_by_amc.png").exists():
        s5.shapes.add_picture(str(CHARTS_DIR / "chart_02_aum_growth_by_amc.png"), Inches(0.8), Inches(1.5), Inches(5.6), Inches(3.2))
    if (CHARTS_DIR / "chart_03_sip_inflow_trend.png").exists():
        s5.shapes.add_picture(str(CHARTS_DIR / "chart_03_sip_inflow_trend.png"), Inches(6.8), Inches(1.5), Inches(5.6), Inches(3.2))
        
    add_card(s5, Inches(0.8), Inches(4.9), Inches(11.6), Inches(1.9), "Key Macro Takeaways", [
        "AUM Dominance: SBI Mutual Fund leads India with Rs. 12.5 Lakh Cr AUM in Dec 2025, with Top 3 AMCs controlling > 40% market share.",
        "SIP Compounding: Monthly SIP inflows exploded from Rs. 11,517 Cr (Jan 2022) to an all-time peak of Rs. 31,002 Cr (Dec 2025)."
    ])

    # -------------------------------------------------------------
    # SLIDE 6: EDA HIGHLIGHTS - DEMOGRAPHICS & GEO DISTRIBUTION
    # -------------------------------------------------------------
    s6 = prs.slides.add_slide(blank_layout)
    add_header(s6, "EDA Highlights: Demographics & Geographic Penetration")
    
    if (CHARTS_DIR / "chart_05_investor_demographics.png").exists():
        s6.shapes.add_picture(str(CHARTS_DIR / "chart_05_investor_demographics.png"), Inches(0.8), Inches(1.5), Inches(5.6), Inches(3.2))
    if (CHARTS_DIR / "chart_06_geographic_distribution.png").exists():
        s6.shapes.add_picture(str(CHARTS_DIR / "chart_06_geographic_distribution.png"), Inches(6.8), Inches(1.5), Inches(5.6), Inches(3.2))
        
    add_card(s6, Inches(0.8), Inches(4.9), Inches(11.6), Inches(1.9), "Demographic Insights", [
        "Youth Influx: Investors aged 26–35 represent the highest transaction volume (38.4%), while 46–55 cohorts hold largest average ticket sizes.",
        "B30 Acceleration: Beyond Top 30 (B30) cities account for 31.8% of total volume, reflecting rapid deepening of retail equity culture."
    ])

    # -------------------------------------------------------------
    # SLIDE 7: FUND PERFORMANCE & QUANTITATIVE RISK METRICS
    # -------------------------------------------------------------
    s7 = prs.slides.add_slide(blank_layout)
    add_header(s7, "Quantitative Risk & Return Analytics Engine")
    
    if (CHARTS_DIR / "chart_10_risk_return_scatter.png").exists():
        s7.shapes.add_picture(str(CHARTS_DIR / "chart_10_risk_return_scatter.png"), Inches(0.8), Inches(1.5), Inches(5.6), Inches(4.8))
        
    add_card(s7, Inches(6.8), Inches(1.5), Inches(5.6), Inches(4.8), "Mathematical Risk Framework", [
        "3-Year CAGR: Compound annualized growth computed across daily historical trading prices.",
        "Sharpe Ratio (Rf=6.5%): Excess return generated per unit of total annualized volatility.",
        "Sortino Ratio: Downside risk penalty isolating negative return volatility from positive upside.",
        "Jensen's Alpha & Beta: OLS regression against NIFTY 100 benchmark index.",
        "Maximum Drawdown: Worst peak-to-trough drop evaluating downside capital protection."
    ])

    # -------------------------------------------------------------
    # SLIDE 8: BLUESTOCK COMPOSITE FUND SCORECARD
    # -------------------------------------------------------------
    s8 = prs.slides.add_slide(blank_layout)
    add_header(s8, "Bluestock Multi-Factor Composite Fund Scorecard")
    
    add_card(s8, Inches(0.8), Inches(1.5), Inches(11.6), Inches(1.5), "Scoring Formula (0 – 100 Scale)", [
        "Score = 30% x (3Y Return Rank) + 25% x (Sharpe Rank) + 20% x (Alpha Rank) + 15% x (Expense Ratio Rank, Inv) + 10% x (Max DD Rank, Inv)",
        "Combines upside alpha generation with downside protection and cost efficiency."
    ])
    
    if (CHARTS_DIR / "benchmark_chart.png").exists():
        s8.shapes.add_picture(str(CHARTS_DIR / "benchmark_chart.png"), Inches(0.8), Inches(3.2), Inches(11.6), Inches(3.6))

    # -------------------------------------------------------------
    # SLIDE 9: BI DASHBOARD - INDUSTRY & PERFORMANCE
    # -------------------------------------------------------------
    s9 = prs.slides.add_slide(blank_layout)
    add_header(s9, "Executive BI Dashboard: Industry & Performance Views")
    
    if (SCREENSHOTS_DIR / "page1_industry_overview.png").exists():
        s9.shapes.add_picture(str(SCREENSHOTS_DIR / "page1_industry_overview.png"), Inches(0.8), Inches(1.5), Inches(5.6), Inches(4.8))
    if (SCREENSHOTS_DIR / "page2_fund_performance.png").exists():
        s9.shapes.add_picture(str(SCREENSHOTS_DIR / "page2_fund_performance.png"), Inches(6.8), Inches(1.5), Inches(5.6), Inches(4.8))

    # -------------------------------------------------------------
    # SLIDE 10: BI DASHBOARD - INVESTOR & SIP TRENDS
    # -------------------------------------------------------------
    s10 = prs.slides.add_slide(blank_layout)
    add_header(s10, "Executive BI Dashboard: Investor Analytics & Market Trends")
    
    if (SCREENSHOTS_DIR / "page3_investor_analytics.png").exists():
        s10.shapes.add_picture(str(SCREENSHOTS_DIR / "page3_investor_analytics.png"), Inches(0.8), Inches(1.5), Inches(5.6), Inches(4.8))
    if (SCREENSHOTS_DIR / "page4_sip_market_trends.png").exists():
        s10.shapes.add_picture(str(SCREENSHOTS_DIR / "page4_sip_market_trends.png"), Inches(6.8), Inches(1.5), Inches(5.6), Inches(4.8))

    # -------------------------------------------------------------
    # SLIDE 11: ADVANCED ANALYTICS & RECOMMENDATION ENGINE
    # -------------------------------------------------------------
    s11 = prs.slides.add_slide(blank_layout)
    add_header(s11, "Advanced Analytics, Risk Engine & Fund Recommender")
    
    add_card(s11, Inches(0.8), Inches(1.5), Inches(5.6), Inches(5.3), "Quantitative Risk Modules", [
        "95% 1-Day Historical VaR & CVaR: Measures extreme tail risk during market shocks.",
        "Rolling 90-Day Sharpe: Evaluates consistency of risk-adjusted outperformance.",
        "Investor Cohort Tracking: Compares 2024 vs 2025 cohort retention and SIP volume.",
        "SIP Attrition Alert: Flags investors with transaction gaps > 35 days for proactive intervention.",
        "Sector HHI Index: Quantifies equity portfolio sector concentration."
    ])
    
    add_card(s11, Inches(6.8), Inches(1.5), Inches(5.6), Inches(5.3), "Risk-Matched Fund Recommender", [
        "Dynamic engine matching user risk appetite (Low, Moderate, High, Very High).",
        "Filters funds strictly within regulatory risk bands and ranks by Composite Score.",
        "Example (Moderate Risk): Mirae Asset Large Cap Fund (Score: 84.4, Sharpe: 1.64, Alpha: 27.0%), Kotak Flexicap Fund (Score: 79.8).",
        "Command: python scripts/recommender.py [RiskProfile]"
    ])

    # -------------------------------------------------------------
    # SLIDE 12: STRATEGIC RECOMMENDATIONS & CONCLUSION
    # -------------------------------------------------------------
    s12 = prs.slides.add_slide(blank_layout)
    bg12 = s12.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
    bg12.fill.solid()
    bg12.fill.fore_color.rgb = c_navy
    bg12.line.fill.background()
    
    t_box12 = s12.shapes.add_textbox(Inches(1.0), Inches(1.2), Inches(11.3), Inches(5.5))
    tf12 = t_box12.text_frame
    tf12.word_wrap = True
    
    p_end_cat = tf12.paragraphs[0]
    p_end_cat.text = "STRATEGIC OUTLOOK & SUMMARY"
    p_end_cat.font.size = Pt(12)
    p_end_cat.font.bold = True
    p_end_cat.font.color.rgb = c_blue
    p_end_cat.space_after = Pt(10)
    
    p_end_t = tf12.add_paragraph()
    p_end_t.text = "Empowering Investors with Transparent Mutual Fund Intelligence"
    p_end_t.font.size = Pt(26)
    p_end_t.font.bold = True
    p_end_t.font.color.rgb = c_white
    p_end_t.space_after = Pt(20)
    
    bullets = [
        "B30 Expansion: Prioritize vernacular onboarding and micro-SIPs to capture emerging Tier 2/3 wealth.",
        "Direct Plan Advantage: Promote transparent cost savings from Direct Plans (0.6%–1.1% fee reduction).",
        "Automated Retention: Deploy automated nudges for at-risk SIP accounts (gaps > 35d) to curb attrition.",
        "Institutional-Grade Tooling: Replace marketing star ratings with Bluestock's quantitative scorecard."
    ]
    for b in bullets:
        p_b = tf12.add_paragraph()
        p_b.text = "✓ " + b
        p_b.font.size = Pt(13)
        p_b.font.color.rgb = RGBColor(226, 232, 240)
        p_b.space_after = Pt(10)
        
    p_thank = tf12.add_paragraph()
    p_thank.text = "\nThank You!  |  Bluestock Fintech Pvt. Ltd."
    p_thank.font.size = Pt(14)
    p_thank.font.bold = True
    p_thank.font.color.rgb = c_gold

    prs.save(str(PPTX_OUT))
    print(f"Presentation successfully compiled to {PPTX_OUT}")

if __name__ == "__main__":
    create_presentation()
