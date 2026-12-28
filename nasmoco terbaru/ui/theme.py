"""Tema visual dashboard Nasmoco."""
import streamlit as st

def apply_theme():
    st.set_page_config(page_title='Nasmoco Retail Sales Forecasting', page_icon='📊', layout='wide')
    st.markdown("""<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');
:root {
  --navy: #111827;
  --navy-2: #1f2a44;
  --red: #a83245;
  --red-soft: #f8eef0;
  --blue: #536b91;
  --ink: #172033;
  --muted: #778196;
  --line: #e7eaf0;
  --surface: #ffffff;
  --canvas: #f6f7f9;
}
.stApp { background: var(--canvas) !important; color: var(--ink) !important; }
html, body, [class*="css"], [data-testid="stMarkdownContainer"] {
  font-family: 'DM Sans', 'Segoe UI', sans-serif !important;
  color: var(--ink);
}
.block-container { max-width: 1500px; padding-top: 1.65rem; padding-bottom: 3rem; }
[data-testid="stHeader"] { background: transparent; }
[data-testid="stToolbar"] { right: 1.5rem; }
/* Sidebar */
[data-testid="stSidebar"] { background: var(--navy) !important; border-right: 1px solid #202b40; }
[data-testid="stSidebar"] > div:first-child { padding-top: 1.4rem; }
[data-testid="stSidebar"] * { color: #e7ebf4 !important; }
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h2 { color: #fff !important; font-size: 1.25rem; letter-spacing: -.03em; }
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] { color: #9ca8bd !important; }
[data-testid="stSidebar"] hr { border-color: #303b50; }
[data-testid="stSidebar"] [data-testid="stRadio"] label { font-size: .91rem !important; font-weight: 600; padding: .22rem 0; }
[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] { gap: .18rem; }
[data-testid="stSidebar"] [data-testid="stFileUploader"] section { background: #1c2940 !important; border: 1px dashed #53617a !important; border-radius: 12px; }
[data-testid="stSidebar"] [data-testid="stFileUploader"] button { color: #fff !important; }
/* Main heading */
.hero {
  position: relative; overflow: hidden;
  background: linear-gradient(112deg, #172235 0%, #24344d 68%, #344762 100%);
  padding: 27px 32px; border-radius: 18px; margin: 0 0 25px;
  border: 1px solid rgba(255,255,255,.08);
  box-shadow: 0 12px 28px rgba(17,24,39,.10);
}
.hero:after { content: ''; position: absolute; width: 230px; height: 230px; right: -55px; top: -125px; border: 1px solid rgba(255,255,255,.13); border-radius: 50%; box-shadow: 0 0 0 28px rgba(255,255,255,.025), 0 0 0 58px rgba(255,255,255,.02); }
.hero h1 { color: #fff !important; font-size: 1.9rem !important; font-weight: 800 !important; letter-spacing: -.045em; margin: 0 0 5px !important; }
.hero p { color: #c7d0e0 !important; font-size: .92rem !important; margin: 0 !important; }
/* KPI and metric cards */
.kpi { background: var(--surface); border: 1px solid var(--line); border-top: 2px solid #d9e0e9; border-radius: 15px; padding: 18px 20px; box-shadow: 0 4px 16px rgba(25,35,55,.035); min-height: 122px; }
.kpi-label { font-size: .76rem; color: var(--muted) !important; font-weight: 700; letter-spacing: .055em; }
.kpi-value { font-size: 1.9rem; color: var(--ink) !important; font-weight: 800; letter-spacing: -.045em; margin-top: 8px; }
.kpi-note { font-size: .78rem; color: var(--muted) !important; margin-top: 4px; }
[data-testid="stMetric"] { background: var(--surface); border: 1px solid var(--line); border-radius: 14px; padding: 15px 17px; box-shadow: 0 3px 12px rgba(25,35,55,.025); }
[data-testid="stMetricLabel"] { color: var(--muted) !important; font-size: .8rem !important; font-weight: 700 !important; }
[data-testid="stMetricValue"] { color: var(--ink) !important; font-size: 1.65rem !important; font-weight: 800 !important; letter-spacing: -.04em; }
[data-testid="stMetricDelta"] { font-size: .78rem !important; }
.section-title { font-size: 1.18rem; font-weight: 800; letter-spacing: -.025em; color: var(--ink) !important; margin: 26px 0 13px; }
h1, h2, h3, h4, h5, h6 { color: var(--ink) !important; letter-spacing: -.025em; }
h2 { font-size: 1.45rem !important; font-weight: 800 !important; }
h3 { font-size: 1.15rem !important; font-weight: 800 !important; }
p, label, .stMarkdown, .stText { color: var(--ink); }
[data-testid="stCaptionContainer"] { color: var(--muted) !important; }
/* Cards around charts, tables and expanders */
[data-testid="stPlotlyChart"], [data-testid="stDataFrame"], [data-testid="stTable"] { background: var(--surface); border: 1px solid var(--line); border-radius: 14px; padding: 7px; box-shadow: 0 3px 13px rgba(25,35,55,.025); }
[data-testid="stDataFrame"] * { color: var(--ink); }
[data-testid="stDataFrame"] [role="columnheader"] { background: #ffffff !important; color: #465268 !important; font-weight: 700 !important; border-bottom: 1px solid #e6e9ef !important; }
[data-testid="stDataFrame"] [role="gridcell"] { background: #ffffff !important; border-bottom: 1px solid #eef0f3 !important; }
[data-testid="stExpander"] { background: #fff; border: 1px solid var(--line); border-radius: 12px; }
/* Inputs */
[data-testid="stSelectbox"] label, [data-testid="stTextInput"] label, [data-testid="stFileUploader"] label { color: #465168 !important; font-weight: 700 !important; font-size: .84rem !important; }
[data-baseweb="select"] > div, [data-testid="stTextInput"] input { border-radius: 9px !important; border-color: #dce1ea !important; background: #fff !important; }
/* Buttons and tabs */
div.stButton > button, div.stDownloadButton > button { background: var(--red); color: #fff !important; border: 1px solid var(--red); border-radius: 9px; font-weight: 700; min-height: 42px; padding: .45rem 1rem; transition: .18s ease; }
div.stButton > button:hover, div.stDownloadButton > button:hover { background: #a91f32; border-color: #a91f32; color: #fff !important; box-shadow: 0 5px 14px rgba(198,40,61,.18); }
.stTabs [data-baseweb="tab"] { color: #68738a !important; font-size: .9rem !important; font-weight: 700; }
.stTabs [aria-selected="true"] { color: var(--red) !important; border-bottom: 2px solid var(--red) !important; }
.stTabs [data-baseweb="tab-highlight"] { background: var(--red) !important; }
.info { background: #eef2ff; border: 1px solid #dce3ff; border-left: 4px solid var(--blue); color: #28365e !important; padding: 13px 16px; border-radius: 10px; font-weight: 600; }
.info * { color: #28365e !important; }
.change-pill { display: inline-block; padding: 5px 10px; border-radius: 999px; font-weight: 800; font-size: .76rem; margin: 3px 0 10px; }
.change-up { background: #e9f8f0; color: #08794b !important; border: 1px solid #c9eedb; }
.change-down { background: #fff0f1; color: #b42335 !important; border: 1px solid #f5d2d7; }
.change-flat { background: #f0f2f6; color: #5c6678 !important; border: 1px solid #e1e5ec; }
[data-testid="stAlert"] { border-radius: 11px; }
@media (max-width: 900px) {
  .block-container { padding-left: 1rem; padding-right: 1rem; }
  .hero { padding: 22px; }
  .hero h1 { font-size: 1.5rem !important; }
  .kpi-value { font-size: 1.55rem; }
}
</style>""", unsafe_allow_html=True)
