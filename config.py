from pathlib import Path
APP_NAME = "VM Optimizer"
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "vm_optimizer.db"
DATA_DIR.mkdir(exist_ok=True)
BENCHMARK_TYPES = ["CPU", "Memory", "Disk"]
DATA_SOURCES = ["Measured", "Manually entered", "Simulated"]
CSV_COLUMNS = [
    "config_name","vcpu","ram_gb","disk_gb","os_name","simultaneous_vms",
    "benchmark_type","run_number","experiment_datetime","data_source",
    "cpu_time_s","events_per_sec","cpu_utilization_pct",
    "memory_throughput_mb_s","memory_time_s","guest_ram_mb","host_ram_mb",
    "read_mb_s","write_mb_s","iops","block_size"
]
