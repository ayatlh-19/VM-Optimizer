import pandas as pd
from io import BytesIO
def csv_bytes(df):
    return df.to_csv(index=False).encode("utf-8-sig")
def summary_report(df, ranking=None):
    lines = ["VM Optimizer — Experimental Summary", "="*38, f"Benchmark records: {len(df)}"]
    if not df.empty:
        lines += [f"Configurations: {df.config_name.nunique()}", f"Data sources: {', '.join(sorted(df.data_source.dropna().unique()))}"]
        for typ in ["CPU","Memory","Disk"]:
            sub=df[df.benchmark_type==typ]
            lines.append(f"{typ} records: {len(sub)}")
    if ranking is not None and not ranking.empty:
        lines += ["", "Optimization ranking:", ranking.to_string(index=False)]
    lines += ["", "Note: recommendations reflect recorded workloads and data only. CPU utilization and RAM pressure are indirect indicators, not electrical energy measurements."]
    return "\\n".join(lines).encode("utf-8")
