#!/usr/bin/env python3
import re
import os
import sys
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import seaborn as sns
from datetime import datetime

# --- CONFIGURATION ---
DEFAULT_LOG_PATH = "charts_anpr_rtsp1_job235.log"
DEFAULT_OUT_DIR = "performance_analytics_report"

def try_parse_ts(line: str):
    m = re.search(r"(\d{4}-\d{2}-\d{2}[ T]\d{2}:\d{2}:\d{2}(?:[.,]\d{3})?)", line)
    if not m: return None
    s = m.group(1).replace(",", ".")
    for fmt in ("%Y-%m-%d %H:%M:%S.%f", "%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M:%S.%f", "%Y-%m-%dT%H:%M:%S"):
        try: return datetime.strptime(s, fmt)
        except ValueError: pass
    return None

def parse_log(path: str) -> pd.DataFrame:
    if not os.path.exists(path):
        if os.path.exists(path + ".log"): path = path + ".log"
        else: raise FileNotFoundError(f"Log file not found: {path}")

    rows = []
    kv_re = re.compile(r"(\b[a-zA-Z_]+\b)\s*=\s*([0-9]+(?:\.[0-9]+)?)")

    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            ts = try_parse_ts(line)
            if not ts: continue
            
            kvs = {k: float(v) for k, v in kv_re.findall(line)}
            lat_ms = kvs.get("latency_ms")
            if lat_ms is None: continue

            # Convert human-readable time to Unix Epoch
            epoch_time = ts.timestamp() 

            rows.append({
                "clock_time": ts, 
                "epoch_time": epoch_time,
                "latency_s": lat_ms / 1000.0
            })

    if not rows:
        raise RuntimeError(f"No valid latency metrics found in {path}")

    df = pd.DataFrame(rows).sort_values("epoch_time")
    
    # --- UPDATED DISTANCE LOGIC ---
    # distance_s = current_event_epoch - previous_event_epoch
    df["time_distance_s"] = df["epoch_time"].diff().fillna(0)
    
    # Rolling Average for trend analysis
    df["latency_rolling"] = df["latency_s"].rolling(window=10, min_periods=1).mean()
    
    return df

def generate_pro_visuals(df, log_path, out_dir):
    sns.set_theme(style="white") 
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 10), sharex=True)
    
    # PLOT 1: LATENCY
    ax1.plot(df["clock_time"], df["latency_s"], color='#1f77b4', alpha=0.2, label="Raw Latency")
    ax1.plot(df["clock_time"], df["latency_rolling"], color='#004c8c', linewidth=2, label="Trend")
    ax1.set_ylabel("Latency (s)", fontweight='bold')
    ax1.set_title(f"SYSTEM STRESS TEST: {os.path.basename(log_path).upper()}", loc='left', fontsize=14, fontweight='bold')
    ax1.legend(frameon=False)

    # PLOT 2: EVENT DISTANCE (EPOCH DELTA)
    # This shows the gap between the actual events
    ax2.fill_between(df["clock_time"], df["time_distance_s"], color='#2ca02c', alpha=0.15)
    ax2.plot(df["clock_time"], df["time_distance_s"], color='#2ca02c', linewidth=1, label="Inter-event Distance (Epoch Δ)")
    
    ax2.set_ylabel("Distance (s)", fontweight='bold')
    ax2.set_xlabel("Time (HH:MM:SS)", fontweight='bold')
    ax2.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M:%S'))
    ax2.legend(frameon=False)

    plt.tight_layout()
    report_path = os.path.join(out_dir, "epoch_distance_report.png")
    plt.savefig(report_path, dpi=300)
    plt.close()
    return report_path

def main():
    log_path = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_LOG_PATH
    out_dir  = sys.argv[2] if len(sys.argv) > 2 else DEFAULT_OUT_DIR
    os.makedirs(out_dir, exist_ok=True)

    df = parse_log(log_path)
    report_file = generate_pro_visuals(df, log_path, out_dir)
    
    # Print the specific distance for the last 5 events
    print("\n[Last 5 Events Distance Check]")
    print(df[['clock_time', 'latency_s', 'time_distance_s']].tail())
    print(f"\nReport Saved: {report_file}")

if __name__ == "__main__":
    main()