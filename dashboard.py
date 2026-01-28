import streamlit as st
import pandas as pd
import plotly.express as px
import glob
import os
import re
from pathlib import Path
from datetime import datetime

# --- CONFIGURATION ---
# ROOT_PATH = "/home/tigerit/Desktop/rtsp_test/rtsp_latency_log_test/analytic_performance_logs"
# ROOT_PATH = "/home/tigerit/Desktop/rtsp_test/rtsp_latency_log_test/analytic_performance_logs_20260128_105349"
ROOT_PATH = "/home/tigerit/Desktop/rtsp_test/rtsp_latency_log_test/analytic_performance_logs_20260128_110905"

st.set_page_config(page_title="RTSP Latency Analytics", layout="wide")

# Professional CSS for Metric Cards
st.markdown("""
    <style>
    .main { background-color: #f8f9fa; }
    div[data-testid="metric-container"] {
        background-color: #ffffff;
        padding: 20px;
        border-radius: 10px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.05);
        border: 1px solid #eee;
    }
    </style>
    """, unsafe_allow_html=True)

st.title("🚀 RTSP Analytic Performance Dashboard")

def parse_log_file(file_path):
    """Parses log lines and extracts timestamps and latency."""
    data = []
    line_pattern = re.compile(r"^(?P<time>\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}).*?latency_sec=(?P<lat>[\d.]+)")
    analytic_name = Path(file_path).stem.replace("analytic_", "")
    
    with open(file_path, 'r') as f:
        for line in f:
            match = line_pattern.search(line)
            if match:
                data.append({
                    "Clock Time": pd.to_datetime(match.group("time")),
                    "Latency (sec)": float(match.group("lat")),
                    "Analytic": analytic_name
                })
    return pd.DataFrame(data)

def load_and_process_data():
    log_files = glob.glob(os.path.join(ROOT_PATH, "*.log"))
    all_frames = []
    
    for file in log_files:
        try:
            df = parse_log_file(file)
            if not df.empty:
                all_frames.append(df)
        except Exception as e:
            st.error(f"Error reading {file}: {e}")
            
    if not all_frames:
        return pd.DataFrame(), pd.DataFrame()

    full_df = pd.concat(all_frames).sort_values("Clock Time")
    
    # Generate Summary Stats (The Report Data)
    summary = full_df.groupby("Analytic").agg({
        "Latency (sec)": ["mean", "max", "min", "count"]
    }).reset_index()
    
    summary.columns = ["Analytic Module", "Avg Latency (s)", "Peak Latency (s)", "Min Latency (s)", "Total Events"]
    summary = summary.round(3) # Professional rounding
    
    return summary, full_df

# --- DATA PROCESSING ---
with st.spinner("Processing performance logs..."):
    summary_df, full_df = load_and_process_data()

if full_df.empty:
    st.error(f"❌ No log files found in `{ROOT_PATH}`.")
else:
    # --- 1. GLOBAL KPI CARDS ---
    st.subheader("🌐 Global System Health")
    c1, c2, c3 = st.columns(3)
    
    c1.metric("Total Jobs", len(summary_df))
    c2.metric("System Mean Latency", f"{full_df['Latency (sec)'].mean():.2f}s")
    
    worst_job = summary_df.loc[summary_df['Avg Latency (s)'].idxmax()]['Analytic Module']
    c3.metric("Bottleneck Module", worst_job)

    st.divider()

    # --- 2. COMPARATIVE PERFORMANCE ---
    st.header("📈 Comparative Performance (All Analytics)")
    use_log = st.checkbox("Use Logarithmic Scale", value=True, help="Switch to Log scale to see fast (ANPR) and slow (MMC) modules together.")

    fig_all = px.line(
        full_df, 
        x="Clock Time", 
        y="Latency (sec)", 
        color="Analytic", 
        title="Latency Comparison Across All Modules",
        markers=True,
        log_y=use_log,
        template="plotly_white",
        color_discrete_sequence=px.colors.qualitative.Prism
    )
    fig_all.update_layout(hovermode="x unified", height=500)
    st.plotly_chart(fig_all, use_container_width=True)

    st.divider()

    # --- 3. DRILL DOWN: INDIVIDUAL INSPECTION ---
    st.header("🔍 Individual Analytic Deep-Dive")
    selected = st.selectbox("Select Analytic Module:", summary_df["Analytic Module"])
    
    if selected:
        df_sub = full_df[full_df["Analytic"] == selected]
        col_a, col_b = st.columns([1, 2])
        
        with col_a:
            st.write(f"**Data Preview: {selected}**")
            st.dataframe(
                df_sub[["Clock Time", "Latency (sec)"]], 
                height=450, 
                use_container_width=True
            )
            
        with col_b:
            st.write(f"**Performance Trend: {selected}**")
            fig_lat = px.line(df_sub, x="Clock Time", y="Latency (sec)", 
                                title="Processing Latency Over Time",
                                markers=True, template="plotly_white")
            st.plotly_chart(fig_lat, use_container_width=True)

    st.divider()

    # --- 4. RECORDING & FINAL REPORTING ---
    st.header("📊 Recorded Performance Summary")
    st.write("This table serves as your final performance record for all processed jobs.")
    st.table(summary_df) # Static table for report clarity

    # --- SIDEBAR RECORDING CONTROLS ---
    st.sidebar.header("💾 Record & Export")
    
    # 1. Export Executive Summary
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    summary_csv = summary_df.to_csv(index=False).encode('utf-8')
    st.sidebar.download_button(
        label="📥 Download Executive Summary",
        data=summary_csv,
        file_name=f"Executive_Latency_Report_{timestamp}.csv",
        mime='text/csv',
    )
    
    # 2. Export Raw Data (The "Master Record")
    master_csv = full_df.to_csv(index=False).encode('utf-8')
    st.sidebar.download_button(
        label="📥 Download Full Raw Data",
        data=master_csv,
        file_name=f"Full_Raw_Log_Data_{timestamp}.csv",
        mime='text/csv',
    )

    if st.sidebar.button("📝 Log Report Generation to Console"):
        print(f"\n--- Report Generated at {datetime.now()} ---")
        print(summary_df.to_string(index=False))
        st.sidebar.success("Recorded to system console.")