import pandas as pd
import numpy as np

DEFAULT_WEIGHTS = {"CPU":40.0, "Memory":30.0, "Disk":20.0, "Host efficiency":10.0}
def _normalise(series, higher_better=True):
    s = pd.to_numeric(series, errors="coerce")
    lo, hi = s.min(), s.max()
    if pd.isna(lo) or pd.isna(hi): return s * np.nan
    if hi == lo: return pd.Series(100.0, index=s.index)
    out = (s-lo)/(hi-lo)*100
    return out if higher_better else 100-out

def recommend(df, weights=None, include_simulated=False):
    weights = weights or DEFAULT_WEIGHTS
    d = df.copy()
    if not include_simulated:
        d = d[d.data_source != "Simulated"]
    if d.empty: return pd.DataFrame(), "No eligible records. Add measured or manually entered benchmark results."
    # Average repetitions at configuration and workload level first.
    parts = []
    cpu = d[d.benchmark_type=="CPU"].groupby("config_name").agg(
        cpu_time_s=("cpu_time_s","mean"), events_per_sec=("events_per_sec","mean"))
    if not cpu.empty:
        cpu_score = pd.concat([_normalise(cpu.cpu_time_s, False), _normalise(cpu.events_per_sec, True)], axis=1).mean(axis=1, skipna=True)
        parts.append(cpu_score.rename("CPU"))
    mem = d[d.benchmark_type=="Memory"].groupby("config_name").memory_throughput_mb_s.mean()
    if not mem.empty: parts.append(_normalise(mem, True).rename("Memory"))
    diskd = d[d.benchmark_type=="Disk"].groupby("config_name").agg(read=("read_mb_s","mean"), write=("write_mb_s","mean"))
    if not diskd.empty: parts.append(pd.concat([_normalise(diskd.read, True), _normalise(diskd.write, True)], axis=1).mean(axis=1, skipna=True).rename("Disk"))
    host = d.groupby("config_name").host_ram_mb.mean().dropna()
    if not host.empty: parts.append(_normalise(host, False).rename("Host efficiency"))
    if not parts: return pd.DataFrame(), "Not enough compatible metric data to calculate a score."
    scores = pd.concat(parts, axis=1)
    available_weight = sum(float(weights.get(c,0)) for c in scores.columns)
    if available_weight <= 0: return pd.DataFrame(), "At least one positive weight is required."
    weighted = sum(scores[c] * float(weights.get(c,0)) for c in scores.columns if float(weights.get(c,0)) > 0)
    weight_present = scores.notna().mul([float(weights.get(c,0)) for c in scores.columns], axis=1).sum(axis=1)
    scores["final_score"] = (weighted / weight_present).where(weight_present > 0)
    scores["metrics_used"] = scores.notna().sum(axis=1)-1
    scores = scores.sort_values("final_score", ascending=False).reset_index(names="config_name")
    return scores, "Scores are relative to eligible configurations in this dataset; they are not universal performance guarantees."
