# import re
# import os
# import pandas as pd
# import matplotlib.pyplot as plt
# import matplotlib.dates as mdates
# import seaborn as sns

# # Professional styling
# sns.set_theme(style="whitegrid", context="talk")

# def process_log_human_way(file_path):
#     rows = []
#     kv_re = re.compile(r"latency_ms\s*=\s*([0-9]+)")
#     ts_re = re.compile(r"(\d{4}-\d{2}-\d{2}[ T]\d{2}:\d{2}:\d{2})")
    
#     with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
#         for line in f:
#             ts_match = ts_re.search(line)
#             lat_match = kv_re.search(line)
#             if ts_match and lat_match:
#                 ts = pd.to_datetime(ts_match.group(1))
#                 rows.append({
#                     "Clock Time": ts.strftime('%H:%M:%S'),
#                     "Unix_Timestamp": ts.timestamp(),
#                     "Latency (sec)": int(lat_match.group(1)) / 1000.0
#                 })
    
#     df = pd.DataFrame(rows).sort_values("Unix_Timestamp").reset_index(drop=True)
#     df["Gap Distance (sec)"] = df["Unix_Timestamp"].diff().fillna(0)
#     df["Event #"] = df.index + 1
#     return df[["Event #", "Clock Time", "Latency (sec)", "Gap Distance (sec)"]]






# # --- DYNAMIC EXECUTION WITH DIRECTORY ---
# # log_file = "charts_mmc_rtsp1_job234.log"
# log_file = "all_analytics.log"







# # 1. Create a dynamic directory name
# base_name = os.path.splitext(log_file)[0]
# output_dir = f"{base_name}_Report"

# # 2. Create the directory if it doesn't exist
# if not os.path.exists(output_dir):
#     os.makedirs(output_dir)
#     print(f"Created directory: {output_dir}")

# # 3. Process Data
# df_final = process_log_human_way(log_file)

# # 4. Save CSV inside the new directory
# csv_path = os.path.join(output_dir, f"{base_name}.csv")
# df_final.to_csv(csv_path, index=False)

# # 5. Visualization
# fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(16, 12), sharex=True)

# time_axis = pd.to_datetime(df_final["Clock Time"], format='%H:%M:%S')
# ax1.plot(time_axis, df_final["Latency (sec)"], marker='o', alpha=0.5, label="Raw Latency")
# ax1.plot(time_axis, df_final["Latency (sec)"].rolling(10).mean(), color='red', label="Trend")
# ax1.set_ylabel("Latency (sec)")
# ax1.set_title(f"System Load Analysis: {log_file}")
# ax1.legend()

# ax2.bar(time_axis, df_final["Gap Distance (sec)"], width=0.0001, color='green', alpha=0.6)

# # Annotate Gaps
# for i, row in df_final.iterrows():
#     if row["Gap Distance (sec)"] > 10:
#         ax2.annotate(f"{int(row['Gap Distance (sec)'])}s Gap", 
#                      (time_axis[i], row["Gap Distance (sec)"]),
#                      textcoords="offset points", xytext=(0,10), ha='center', fontweight='bold')

# ax2.set_ylabel("Gap Between Cars (sec)")
# ax2.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M:%S'))

# plt.tight_layout()

# # 6. Save PNG inside the new directory
# png_path = os.path.join(output_dir, f"{base_name}.png")
# plt.savefig(png_path)

# print(f"Success! Files saved in: {output_dir}")
# print(f" - CSV: {csv_path}")
# print(f" - PNG: {png_path}")









import re
import os
import json
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import seaborn as sns

# Professional styling
sns.set_theme(style="whitegrid", context="talk")

def process_all_analytics(file_path):
    rows = []
    
    if not os.path.exists(file_path):
        print(f"❌ Error: {file_path} not found.")
        return pd.DataFrame()

    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
        for line in f:
            # 1. Extract the Timestamp
            ts_match = re.search(r"^(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})", line)
            
            # 2. Extract Latency
            lat_match = re.search(r"latency_ms=(\d+)", line)
            
            # 3. Extract Payload (Targeting the 'analytic' key specifically)
            # This regex looks for the word analytic even if it's heavily escaped
            analytic_match = re.search(r'analytic\\?":\s*\\?"([^\\"]+)', line)
            
            if ts_match and lat_match:
                # We found the core data
                timestamp = pd.to_datetime(ts_match.group(1))
                latency_sec = int(lat_match.group(1)) / 1000.0
                
                # Get analytic name from match, or default to General
                analytic_type = analytic_match.group(1) if analytic_match else "General"
                
                rows.append({
                    "Clock Time": timestamp,
                    "Latency (sec)": latency_sec,
                    "Analytic": analytic_type
                })
    
    return pd.DataFrame(rows)

# --- EXECUTION ---
log_file = "all_analytics.log"
output_dir = "Analytic_Wise_Performance_Report"

if not os.path.exists(output_dir):
    os.makedirs(output_dir)

print(f"🔍 Analyzing log data...")
df_all = process_all_analytics(log_file)

if df_all.empty:
    print("❌ Critical Error: Still no data found.")
    print("Please check if the file 'all_analytics.log' is empty or has a different date format.")
else:
    # Generate charts for each Analytic Type
    for analytic_name, group in df_all.groupby("Analytic"):
        print(f"📊 Generating report for: {analytic_name}")
        
        group = group.sort_values("Clock Time").reset_index(drop=True)
        group["Gap (sec)"] = group["Clock Time"].diff().dt.total_seconds().fillna(0)
        
        # Save CSV
        group.to_csv(os.path.join(output_dir, f"{analytic_name}_stats.csv"), index=False)
        
        # Visualization
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(15, 10))
        
        # Plot 1: Latency Trend
        sns.lineplot(data=group, x="Clock Time", y="Latency (sec)", ax=ax1, marker='o', color='blue')
        ax1.set_title(f"Performance Trend: {analytic_name}", fontsize=16, fontweight='bold')
        ax1.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M:%S'))
        
        # Plot 2: Processing Gaps
        ax2.bar(group["Clock Time"], group["Gap (sec)"], color='green', alpha=0.4, width=0.0001)
        ax2.set_ylabel("Idle Time (sec)")
        ax2.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M:%S'))
        
        plt.tight_layout()
        plt.savefig(os.path.join(output_dir, f"{analytic_name}_report.png"))
        plt.close()

    # Create Summary Dashboard
    plt.figure(figsize=(10, 6))
    summary = df_all.groupby("Analytic")["Latency (sec)"].mean().sort_values()
    summary.plot(kind='bar', color='teal')
    plt.title("Average System Latency by Analytic Module")
    plt.ylabel("Seconds")
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, "System_Comparison.png"))
    
    print(f"✅ Success! View reports in the '{output_dir}' folder.")