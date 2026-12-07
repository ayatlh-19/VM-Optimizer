# VM Optimizer

A local Streamlit application for VM benchmark data collection, analysis, comparison and transparent resource recommendations. Designed for a Master's project in Virtualization and Cloud Computing.

## Interface design
The app uses a high-contrast light theme: soft blue-gray page background, white surfaces, navy typography, blue action buttons, readable form controls and light Plotly charts. This is designed for clear projection and screenshots.

## Features
- SQLite persistence; data survives app restarts.
- Manual entry and CSV import with duplicate protection.
- Experiment management, per-run records and descriptive statistics.
- CPU, memory and disk analysis with interactive Plotly charts.
- Configuration comparison and weighted rule-based recommendation.
- Strategy comparison, indirect resource-efficiency indicators, CSV and text exports.
- Explicit labels for Measured, Manually entered and Simulated data.

## Requirements
Python 3.10 or newer. No cloud service, Docker, paid API or online database is needed.

## Run on Windows / VS Code
Open this folder in VS Code, then in its terminal:

```powershell
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

Open the local URL printed by Streamlit (normally http://localhost:8501).

## Workflow
1. Add one row for each benchmark repetition, or use the CSV Import page.
2. Use the Dashboard and analysis pages to inspect the data.
3. Use Configuration Comparison to compare configurations.
4. Set weights on Intelligent Resource Optimization and calculate the ranking.
5. Export all or filtered records and the summary report.

## CSV format
Download the template from the CSV Import page. Required columns:
`config_name, vcpu, ram_gb, benchmark_type, run_number, experiment_datetime, data_source`.
Optional columns include `disk_gb, os_name, simultaneous_vms, cpu_time_s, events_per_sec, cpu_utilization_pct, memory_throughput_mb_s, memory_time_s, guest_ram_mb, host_ram_mb, read_mb_s, write_mb_s, iops, block_size`.
Use benchmark types `CPU`, `Memory`, `Disk`; data sources `Measured`, `Manually entered`, `Simulated`. Numeric values must be non-negative, vCPU and RAM positive. Duplicate experiment keys are skipped.

## Recommendation method
Repeated runs are averaged by configuration for each metric. Metrics are normalized to 0–100 across eligible configurations. Lower CPU execution time is better; higher events/s, memory throughput, disk throughput and IOPS are better; lower recorded host RAM usage is treated as a proxy for lower host memory pressure. Default category weights are CPU 40%, Memory 30%, Disk 20%, Host efficiency 10%. Missing metrics are excluded and available weights are renormalized for each configuration. The score is relative to the current dataset and tested workload, not a universal optimum. Do not mix simulated records with measured data unless explicitly selected.

## Data integrity and limitations
The database starts empty; no sample measurements are silently inserted. Each record retains its source label. CPU utilization and host RAM pressure are indirect resource indicators, not actual energy consumption. Electrical energy is only reported if reliable energy measurements are entered (this version does not infer it). PDF generation and direct live VM monitoring are not included; the application analyzes entered/imported benchmark records.
