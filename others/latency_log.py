#!/usr/bin/env python3
import re
import os
import sys
import math
from datetime import datetime
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# --- CONFIGURATION ---
# Added .log extension to fix your FileNotFoundError
DEFAULT_LOG_PATH = "charts_anpr_rtsp1_job235.log" 
DEFAULT_OUT_DIR = "analytics_results"

def try_parse_ts(line: str):
    m = re.search(r"(\d{4}-\d{2}-\d{2}[ T]\d{2}:\d{2}:\d{2}(?:[.,]\d{3})?)", line)
    if not m: return None
    s = m.group(1).replace(",", ".")
    for fmt in ("%Y-%m-%d %H:%M:%S.%f", "%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M:%S.%f", "%Y-%m-%dT%H:%M:%S"):
        try: return datetime.strptime(s, fmt)
        except ValueError: pass
    return None

def parse_log(path: str) -> pd.DataFrame:
    # Logic Fix: If user forgot .log, try to find it
    if not os.path.exists(path):
        if os.path.exists(path + ".log"):
            path = path + ".log"
        else:
            raise FileNotFoundError(f"Log file not found: {path} (checked with and without .log)")

    rows = []
    fallback_event_no = 0
    event_re = re.compile(r"\bEvent\s*#?\s*(\d+)\b", re.IGNORECASE)
    kv_re = re.compile(r"(\b[a-zA-Z_]+\b)\s*=\s*([0-9]+(?:\.[0-9]+)?)")

    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            line = line.strip()
            if not line: continue
            ts = try_parse_ts(line)
            m_ev = event_re.search(line)
            event_no = int(m_ev.group(1)) if m_ev else (fallback_event_no := fallback_event_no + 1)
            
            kvs = {k: float(v) for k, v in kv_re.findall(line)}
            
            event_ms = kvs.get("event_ms")
            recv_ms = kvs.get("recv_ms")
            lat_ms = kvs.get("latency_ms")
            lat_sec = kvs.get("latency_sec")

            if lat_ms is None and lat_sec is not None: lat_ms = lat_sec * 1000.0
            if lat_ms is None and event_ms and recv_ms: lat_ms = recv_ms - event_ms
            
            if lat_ms is None: continue

            rows.append({
                "ts": ts,
                "event_no": event_no,
                "latency_ms": lat_ms,
            })

    if not rows:
        raise RuntimeError(f"No valid latency data found in {path}")

    df = pd.DataFrame(rows)
    # Fill missing timestamps and compute elapsed time
    df["ts"] = df["ts"].ffill().bfill()
    df["t"] = (df["ts"] - df["ts"].iloc[0]).dt.total_seconds()
    df["latency_s"] = df["latency_ms"] / 1000.0
    
    # --- NEW LOGIC: DISTANCE BETWEEN EVENTS ---
    # Calculates the gap (in seconds) from the previous event
    df["distance_s"] = df["ts"].diff().dt.total_seconds().fillna(0)
    
    return df.sort_values("t").reset_index(drop=True)

def main():
    # Use command line args or defaults
    log_path = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_LOG_PATH
    out_dir  = sys.argv[2] if len(sys.argv) > 2 else DEFAULT_OUT_DIR
    os.makedirs(out_dir, exist_ok=True)

    print(f"Reading: {log_path}")
    df = parse_log(log_path)

    # 1. Latency & Distance Over Time
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 10))
    
    ax1.plot(df["t"], df["latency_s"], color='tab:blue', label="Latency")
    ax1.set_ylabel("Latency (s)")
    ax1.set_title(f"Performance Analysis: {os.path.basename(log_path)}")
    ax1.legend()

    ax2.bar(df["t"], df["distance_s"], color='tab:orange', alpha=0.6, label="Distance (Gap)")
    ax2.set_ylabel("Inter-Event Gap (s)")
    ax2.set_xlabel("Test Elapsed Time (s)")
    ax2.legend()

    plt.tight_layout()
    plot_path = os.path.join(out_dir, "latency_distance_summary.png")
    plt.savefig(plot_path)
    plt.close()

    # Summary Statistics
    print(f"\n--- TEST SUMMARY ({len(df)} events) ---")
    print(f"Avg Latency:  {df['latency_s'].mean():.3f}s")
    print(f"Max Latency:  {df['latency_s'].max():.3f}s")
    print(f"Avg Distance: {df['distance_s'].mean():.3f}s")
    print(f"Charts saved to: {out_dir}")

if __name__ == "__main__":
    main()