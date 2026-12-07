import pandas as pd
import numpy as np

METRICS = {
    "CPU": ["cpu_time_s", "events_per_sec", "cpu_utilization_pct"],
    "Memory": ["memory_throughput_mb_s", "memory_time_s", "guest_ram_mb", "host_ram_mb"],
    "Disk": ["read_mb_s", "write_mb_s", "iops"]
}
def valid_data(df):
    if df.empty: return df.copy()
    return df.copy().replace([np.inf, -np.inf], np.nan)

def grouped_stats(df, metric, benchmark=None):
    d = valid_data(df)
    if benchmark: d = d[d.benchmark_type == benchmark]
    if metric not in d: return pd.DataFrame()
    cols = ["config_name", "vcpu", "ram_gb"]
    return d.groupby(cols, dropna=False)[metric].agg(["mean","min","max","std","count"]).reset_index()

def configuration_summary(df):
    if df.empty: return pd.DataFrame()
    return df.groupby("config_name").agg(vcpu=("vcpu","first"), ram_gb=("ram_gb","first"),
        runs=("id","count"), benchmark_types=("benchmark_type", lambda x: ", ".join(sorted(set(x))))).reset_index()

def explain_metric(df, metric, higher_better=True, label="metric"):
    d = df.dropna(subset=[metric]) if metric in df else pd.DataFrame()
    if d.empty: return f"No {label} measurements are available yet."
    means = d.groupby("config_name")[metric].mean()
    winner = means.idxmax() if higher_better else means.idxmin()
    return f"{winner} currently has the strongest average {label} ({means[winner]:.2f}). This conclusion applies only to the recorded workload and measurements."
