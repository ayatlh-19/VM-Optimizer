import streamlit as st
import pandas as pd
import plotly.express as px
from database import get_all

def load_data():
    return get_all()

def theme():
    st.markdown("""
    <style>
    :root {
      --ink:#172B4D; --muted:#60738A; --blue:#2563EB; --cyan:#0891B2;
      --canvas:#F4F7FB; --surface:#FFFFFF; --line:#E2E8F0;
    }
    html, body, [data-testid="stAppViewContainer"], .stApp {
      background:#F4F7FB !important; color:var(--ink) !important;
      font-family: Inter, ui-sans-serif, system-ui, -apple-system, "Segoe UI", sans-serif;
    }
    [data-testid="stHeader"] { background:rgba(244,247,251,.92) !important; }
    [data-testid="stSidebar"] {
      background:#FFFFFF !important; border-right:1px solid #E2E8F0 !important;
    }
    [data-testid="stSidebar"] * { color:#243B53 !important; }
    [data-testid="stSidebar"] [aria-current="page"] {
      background:#EAF2FF !important; border-radius:9px;
    }
    .block-container { padding-top:2rem; padding-bottom:3rem; max-width:1500px; }
    h1,h2,h3,h4 { color:#142B4A !important; letter-spacing:-.025em; }
    h1 { font-weight:800 !important; font-size:2.15rem !important; }
    h2 { font-weight:750 !important; font-size:1.45rem !important; }
    h3 { font-weight:700 !important; font-size:1.12rem !important; }
    p, label, li, .stMarkdown, [data-testid="stCaptionContainer"] {
      color:#334B68 !important;
    }
    [data-testid="stMetric"] {
      background:#FFFFFF !important; border:1px solid #E2E8F0 !important;
      padding:17px 18px !important; border-radius:14px !important;
      box-shadow:0 3px 12px rgba(15,40,75,.045) !important;
    }
    [data-testid="stMetricLabel"] { color:#60738A !important; font-weight:600 !important; }
    [data-testid="stMetricValue"] { color:#142B4A !important; font-weight:800 !important; }
    [data-testid="stMetricDelta"] { color:#087E65 !important; }
    div[data-testid="stDataFrame"], div[data-testid="stTable"] {
      background:#FFFFFF !important; border:1px solid #E2E8F0 !important;
      border-radius:12px !important; overflow:hidden;
    }
    div[data-testid="stPlotlyChart"] {
      background:#FFFFFF; border:1px solid #E5EAF2; border-radius:14px;
      padding:8px 8px 0; box-shadow:0 3px 12px rgba(15,40,75,.035);
    }
    .stButton > button, .stDownloadButton > button {
      background:#2563EB !important; color:#FFFFFF !important;
      border:1px solid #2563EB !important; border-radius:9px !important;
      font-weight:650 !important; padding:.52rem 1rem !important;
      box-shadow:0 2px 5px rgba(37,99,235,.13);
    }
    .stButton > button:hover, .stDownloadButton > button:hover {
      background:#1D4ED8 !important; border-color:#1D4ED8 !important;
    }
    input, textarea, [data-baseweb="select"] > div, [data-testid="stNumberInput"] input {
      background:#FFFFFF !important; color:#172B4D !important;
      border-color:#CBD5E1 !important; border-radius:8px !important;
    }
    [data-testid="stAlert"] { border-radius:11px !important; }
    hr { border-color:#E2E8F0 !important; }
    </style>
    """, unsafe_allow_html=True)

def header(title, desc=""):
    st.title(title)
    if desc:
        st.markdown(f"<p style='color:#60738A !important;font-size:1rem;margin-top:-.55rem'>{desc}</p>", unsafe_allow_html=True)

def filtered(df):
    if df.empty: return df
    with st.sidebar:
        st.subheader("Data filters")
        configs=st.multiselect("Configurations", sorted(df.config_name.dropna().unique()), default=sorted(df.config_name.dropna().unique()))
        types=st.multiselect("Benchmark types", ["CPU","Memory","Disk"], default=["CPU","Memory","Disk"])
        sources=st.multiselect("Data sources", sorted(df.data_source.dropna().unique()), default=sorted(df.data_source.dropna().unique()))
    return df[df.config_name.isin(configs)&df.benchmark_type.isin(types)&df.data_source.isin(sources)]

def plot_metric(df, metric, title, higher=True):
    d=df.dropna(subset=[metric]) if metric in df else pd.DataFrame()
    if d.empty:
        st.info(f"No {title.lower()} data available.")
        return
    agg=d.groupby("config_name",as_index=False)[metric].mean()
    fig=px.bar(agg,x="config_name",y=metric,color="config_name",title=title,template="plotly_white")
    fig.update_layout(
      paper_bgcolor="white", plot_bgcolor="white", font_color="#243B53",
      title_font_color="#142B4A", legend_title_text="Configuration",
      margin=dict(l=20,r=20,t=55,b=20), xaxis_title="Configuration",
      yaxis_title=title, hoverlabel=dict(bgcolor="white",font_color="#172B4D")
    )
    fig.update_xaxes(showgrid=False, linecolor="#DCE4EE")
    fig.update_yaxes(gridcolor="#EDF1F6", zerolinecolor="#DCE4EE")
    st.plotly_chart(fig,use_container_width=True)
    from benchmark_analysis import explain_metric
    st.info(explain_metric(d,metric,higher,title))
