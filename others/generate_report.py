import pandas as pd
import glob
import os
import re
from pathlib import Path
from datetime import datetime

# --- CONFIGURATION ---
LOG_PATH = "/home/tigerit/Desktop/rtsp_test/rtsp_latency_log_test/analytic_performance_logs"
REPORT_OUTPUT_DIR = "/home/tigerit/Desktop/rtsp_test/rtsp_latency_log_test/reports"

# Ensure output directory exists
os.makedirs(REPORT_OUTPUT_DIR, exist_ok=True)

def parse_logs():
    """Extracts raw data from all .log files in the directory."""
    all_data = []
    # Regex to extract Timestamp and Latency
    line_pattern = re.compile(r"^(?P<time>\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}).*?latency_sec=(?P<lat>[\d.]+)")
    
    log_files = glob.glob(os.path.join(LOG_PATH, "*.log"))
    
    for file in log_files:
        analytic_name = Path(file).stem.replace("analytic_", "")
        with open(file, 'r') as f:
            for line in f:
                match = line_pattern.search(line)
                if match:
                    all_data.append({
                        "Timestamp": pd.to_datetime(match.group("time")),
                        "Analytic_Module": analytic_name,
                        "Latency_Sec": float(match.group("lat"))
                    })
    return pd.DataFrame(all_data)

def generate_and_save_report():
    print("🚀 Starting Report Generation...")
    
    # 1. Load Data
    df = parse_logs()
    if df.empty:
        print("❌ No data found to record.")
        return

    # 2. Mathematical Calculations
    # Sort chronologically for accurate reporting
    df = df.sort_values(["Analytic_Module", "Timestamp"])

    # 3. Create Executive Summary Table
    report_summary = df.groupby("Analytic_Module").agg(
        Total_Events=('Latency_Sec', 'count'),
        Average_Latency=('Latency_Sec', 'mean'),
        Max_Peak_Latency=('Latency_Sec', 'max'),
        Min_Latency=('Latency_Sec', 'min')
    ).reset_index()

    # Round values for professionalism
    report_summary = report_summary.round(3)

    # 4. Generate Filename with Timestamp
    timestamp_str = datetime.now().strftime("%Y%m%d_%H%M%S")
    summary_filename = f"Executive_Summary_{timestamp_str}.csv"
    raw_data_filename = f"Full_Raw_Data_{timestamp_str}.csv"

    # 5. Save to Disk
    summary_path = os.path.join(REPORT_OUTPUT_DIR, summary_filename)
    raw_path = os.path.join(REPORT_OUTPUT_DIR, raw_data_filename)

    report_summary.to_csv(summary_path, index=False)
    df.to_csv(raw_path, index=False)

    print(f"✅ Report successfully recorded!")
    print(f"📊 Summary: {summary_path}")
    print(f"📝 Raw Data: {raw_path}")
    
    # Print summary to console for immediate debug
    print("\n--- PERFORMANCE PREVIEW ---")
    print(report_summary.to_string(index=False))

if __name__ == "__main__":
    generate_and_save_report()