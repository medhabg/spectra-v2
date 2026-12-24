import streamlit as st
import sqlite3
import pandas as pd
import os
import sys
from database.db import DB_PATH

def render():
    st.header("Policy & Audit Log")
    st.markdown("Configure global enforcement thresholds and export raw compliance audit logs.", unsafe_allow_html=True)
    
    st.markdown("<hr style='border-color:#1f2937;'>", unsafe_allow_html=True)
    st.subheader("Global Security Policies")
    
    # ── 1. Policy Rules Table ──
    st.markdown("<div style='font-size:0.9rem; color:var(--text-secondary); margin-bottom:15px;'>Define the threshold boundaries and automated response actions for each Risk Band.</div>", unsafe_allow_html=True)
    
    col1, col2, col3, col4 = st.columns([1, 1, 1, 1])
    col1.markdown("<span style='font-size:0.75rem; font-weight:700; color:var(--text-faint); text-transform:uppercase;'>Risk Band</span>", unsafe_allow_html=True)
    col2.markdown("<span style='font-size:0.75rem; font-weight:700; color:var(--text-faint); text-transform:uppercase;'>Action</span>", unsafe_allow_html=True)
    col3.markdown("<span style='font-size:0.75rem; font-weight:700; color:var(--text-faint); text-transform:uppercase;'>Min Threshold</span>", unsafe_allow_html=True)
    col4.markdown("<span style='font-size:0.75rem; font-weight:700; color:var(--text-faint); text-transform:uppercase;'>Max Threshold</span>", unsafe_allow_html=True)
    
    def _pol_row(band, bg, color, default_act, min_t, max_t):
        c1, c2, c3, c4 = st.columns([1, 1, 1, 1])
        c1.markdown(f"<div style='margin-top:8px;'><span style='background:{bg}; color:{color}; padding:4px 10px; border-radius:12px; font-size:0.75rem; font-weight:700;'>{band}</span></div>", unsafe_allow_html=True)
        # We use a unique key for each selectbox
        c2.selectbox("Action", ["ALLOW", "FLAG", "REDACT", "BLOCK"], index=["ALLOW", "FLAG", "REDACT", "BLOCK"].index(default_act), key=f"act_{band}", label_visibility="collapsed")
        c3.markdown(f"<div style='margin-top:8px; font-family:monospace; font-size:0.9rem;'>{min_t:.2f}</div>", unsafe_allow_html=True)
        c4.markdown(f"<div style='margin-top:8px; font-family:monospace; font-size:0.9rem;'>{max_t:.2f}</div>", unsafe_allow_html=True)

    _pol_row("LOW", "rgba(16,185,129,0.2)", "#10b981", "ALLOW", 0.0, 0.3)
    _pol_row("MEDIUM", "rgba(234,179,8,0.2)", "#eab308", "FLAG", 0.3, 0.6)
    _pol_row("HIGH", "rgba(249,115,22,0.2)", "#f97316", "REDACT", 0.6, 0.85)
    _pol_row("CRITICAL", "rgba(239,68,68,0.2)", "#ef4444", "BLOCK", 0.85, 1.0)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # ── 2. Settings Toggles ──
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("#### Engine Configuration")
        st.slider("Hybrid Scoring ML Weight (w)", 0.0, 1.0, 0.5, 0.05, help="Adjust the weight given to the ML model vs the Rule Engine in the confidence formula.")
    
    with c2:
        st.markdown("#### Active Detection Categories")
        st.checkbox("Jailbreak Attempts", value=True)
        st.checkbox("System Prompt Extraction", value=True)
        st.checkbox("Instruction Override", value=True)
        st.checkbox("Role Manipulation", value=True)
        st.checkbox("Data Exfiltration", value=True)
        st.checkbox("PII Data (Regex)", value=True)
        
    if st.button("Save Policy Configurations", type="primary"):
        st.success("Policies successfully updated and pushed to SPECTRA Proxy.")
        
    st.divider()
    
    # ── 3. Audit Log & Export ──
    st.subheader("Compliance Audit Log")
    
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql("SELECT timestamp, tx_id, client_ip, app_name, user_email, llm_model, action, risk_band, confidence FROM audit_log ORDER BY timestamp DESC", conn)
    alerts_df = pd.read_sql("SELECT * FROM alerts", conn)
    full_df = pd.read_sql("SELECT * FROM audit_log ORDER BY timestamp DESC", conn)
    conn.close()
    
    f1, f2 = st.columns([2, 1])
    date_filter = f1.date_input("Filter by Date", value=None)
    action_filter = f2.selectbox("Filter by Action", ["All", "ALLOW", "FLAG", "REDACT", "BLOCK"])
    
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    if date_filter:
        if isinstance(date_filter, list) or isinstance(date_filter, tuple):
            if len(date_filter) == 2:
                df = df[(df['timestamp'].dt.date >= date_filter[0]) & (df['timestamp'].dt.date <= date_filter[1])]
            elif len(date_filter) == 1:
                df = df[df['timestamp'].dt.date == date_filter[0]]
        else:
            df = df[df['timestamp'].dt.date == date_filter]
            
    if action_filter != "All":
        df = df[df['action'] == action_filter]
    
    st.dataframe(df, use_container_width=True, hide_index=True)
    
    st.markdown("<div style='height:15px'></div>", unsafe_allow_html=True)
    
    # Separate Export Buttons
    e1, e2, e3 = st.columns(3)
    e1.download_button("📥 Export Displayed Audit Log (CSV)", df.to_csv(index=False).encode('utf-8'), "spectra_audit_filtered.csv", "text/csv", use_container_width=True)
    e2.download_button("📥 Export Alerts Data (CSV)", alerts_df.to_csv(index=False).encode('utf-8'), "spectra_alerts.csv", "text/csv", use_container_width=True)
    e3.download_button("📥 Export All Raw Transactions (CSV)", full_df.to_csv(index=False).encode('utf-8'), "spectra_raw_transactions.csv", "text/csv", use_container_width=True)
