import sqlite3
import pandas as pd
from config import DB_PATH, CSV_COLUMNS

def connect():
    con = sqlite3.connect(DB_PATH, check_same_thread=False)
    con.row_factory = sqlite3.Row
    return con

def init_db():
    with connect() as con:
        con.execute("""
        CREATE TABLE IF NOT EXISTS benchmarks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            config_name TEXT NOT NULL, vcpu INTEGER NOT NULL CHECK(vcpu>0),
            ram_gb REAL NOT NULL CHECK(ram_gb>0), disk_gb REAL,
            os_name TEXT, simultaneous_vms INTEGER DEFAULT 1,
            benchmark_type TEXT NOT NULL, run_number INTEGER NOT NULL,
            experiment_datetime TEXT NOT NULL, data_source TEXT NOT NULL,
            cpu_time_s REAL, events_per_sec REAL, cpu_utilization_pct REAL,
            memory_throughput_mb_s REAL, memory_time_s REAL,
            guest_ram_mb REAL, host_ram_mb REAL, read_mb_s REAL, write_mb_s REAL,
            iops REAL, block_size TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(config_name, benchmark_type, run_number, experiment_datetime)
        )
        """)
        con.commit()

def get_all():
    with connect() as con:
        return pd.read_sql_query("SELECT * FROM benchmarks ORDER BY experiment_datetime DESC, id DESC", con)

def insert_record(record):
    keys = [k for k in CSV_COLUMNS if k in record]
    sql = f"INSERT INTO benchmarks ({','.join(keys)}) VALUES ({','.join(['?']*len(keys))})"
    with connect() as con:
        con.execute(sql, [record.get(k) for k in keys])
        con.commit()

def insert_many(df):
    count = 0
    for _, row in df.iterrows():
        rec = row.where(pd.notna(row), None).to_dict()
        try:
            insert_record(rec); count += 1
        except sqlite3.IntegrityError:
            continue
    return count

def delete_record(record_id):
    with connect() as con:
        con.execute("DELETE FROM benchmarks WHERE id=?", (int(record_id),)); con.commit()

def update_record(record_id, field, value):
    allowed = set(CSV_COLUMNS)
    if field not in allowed: raise ValueError("Unsupported field")
    with connect() as con:
        con.execute(f"UPDATE benchmarks SET {field}=? WHERE id=?", (value, int(record_id))); con.commit()

def clear_simulated():
    with connect() as con:
        cur = con.execute("DELETE FROM benchmarks WHERE data_source='Simulated'")
        con.commit()
        return cur.rowcount
