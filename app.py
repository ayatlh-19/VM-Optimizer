import streamlit as st
from database import init_db, get_all
from ui_helpers import theme, header
init_db()
st.set_page_config(page_title="VM Optimizer", page_icon="🖥️", layout="wide")
theme()
header("VM Optimizer", "Virtual Machine Performance Analysis & Resource Optimization Platform")
st.markdown("### Benchmarking → Analysis → Comparison → Recommendation")
df=get_all()
a,b,c,d=st.columns(4)
a.metric("Benchmark runs",len(df))
b.metric("Configurations",df.config_name.nunique() if not df.empty else 0)
b2=df[df.benchmark_type=="CPU"] if not df.empty else df
c.metric("CPU records",len(b2))
d.metric("Simulated records",int((df.data_source=="Simulated").sum()) if not df.empty else 0)
st.info("Use the pages in the left sidebar to add measurements, import CSV files, analyze performance and calculate a transparent recommendation.")
st.markdown("**Data integrity:** the database starts empty. Simulated data is never added automatically.")
st.markdown("**Energy note:** CPU utilization and host RAM pressure are indirect resource indicators; actual electrical energy requires a power measurement.")
