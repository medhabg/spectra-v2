import streamlit as st
import sqlite3
import pandas as pd
import json
import os
import sys

from database.db import DB_PATH

def render():
    st.header("Traffic Logs")
    st.markdown("Real-time log of all LLM traffic intercepted by the SPECTRA proxy.")
    
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql("SELECT * FROM audit_log ORDER BY timestamp DESC LIMIT 50", conn)
    conn.close()
    
    if df.empty:
        st.info("No transactions logged.")
        return
        
    c1, c2, c3, c4 = st.columns([1, 2, 0.5, 0.5])
    date_filter = c1.date_input("Date Range", value=None)
    search_filter = c2.text_input("Search transactions...")
    c3.markdown("<br>", unsafe_allow_html=True)
    c4.markdown("<br>", unsafe_allow_html=True)
    
    # Filtering logic
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    if date_filter:
        if isinstance(date_filter, list) or isinstance(date_filter, tuple):
            if len(date_filter) == 2:
                df = df[(df['timestamp'].dt.date >= date_filter[0]) & (df['timestamp'].dt.date <= date_filter[1])]
            elif len(date_filter) == 1:
                df = df[df['timestamp'].dt.date == date_filter[0]]
        else:
            df = df[df['timestamp'].dt.date == date_filter]
            
    if search_filter:
        df = df[df.astype(str).apply(lambda x: x.str.contains(search_filter, case=False, na=False)).any(axis=1)]
        
    c4.download_button("Export CSV", df.to_csv(index=False).encode('utf-8'), "spectra_traffic.csv", "text/csv", use_container_width=True)
    
    st.markdown("### Recent Traffic")
    
    # Column Headers (Updated)
    hc1, hc2, hc3, hc4, hc5, hc6, hc7, hc8 = st.columns([1, 1, 1, 1, 1, 1, 1, 0.5])
    hc1.markdown("<span style='font-size:0.7rem;color:var(--text-faint);font-weight:bold;'>TIME</span>", unsafe_allow_html=True)
    hc2.markdown("<span style='font-size:0.7rem;color:var(--text-faint);font-weight:bold;'>DETECTION</span>", unsafe_allow_html=True)
    hc3.markdown("<span style='font-size:0.7rem;color:var(--text-faint);font-weight:bold;'>CONFIDENCE</span>", unsafe_allow_html=True)
    hc4.markdown("<span style='font-size:0.7rem;color:var(--text-faint);font-weight:bold;'>RISK</span>", unsafe_allow_html=True)
    hc5.markdown("<span style='font-size:0.7rem;color:var(--text-faint);font-weight:bold;'>ACTION</span>", unsafe_allow_html=True)
    hc6.markdown("<span style='font-size:0.7rem;color:var(--text-faint);font-weight:bold;'>SANITIZATION</span>", unsafe_allow_html=True)
    hc7.markdown("<span style='font-size:0.7rem;color:var(--text-faint);font-weight:bold;'>POLICY</span>", unsafe_allow_html=True)
    hc8.markdown("<span style='font-size:0.7rem;color:var(--text-faint);font-weight:bold;'>DETAILS</span>", unsafe_allow_html=True)
    st.markdown("<hr style='margin:0 0 10px 0;'>", unsafe_allow_html=True)
    
    for idx, row in df.iterrows():
        # Action styling
        act = row['action']
        if act == "BLOCK":
            a_c = "#ef4444"
        elif act == "ALLOW":
            a_c = "#10b981"
        else:
            a_c = "#f97316"
            
        act_html = f"<span style='color:{a_c}; font-weight:800; font-size:0.8rem;'>{act}</span>"
        
        # Risk styling
        risk = row['risk_band']
        if risk == "CRITICAL":
            r_bg, r_c = "rgba(239,68,68,0.2)", "#ef4444"
        elif risk == "HIGH":
            r_bg, r_c = "rgba(249,115,22,0.2)", "#f97316"
        elif risk == "MEDIUM":
            r_bg, r_c = "rgba(234,179,8,0.2)", "#eab308"
        else:
            r_bg, r_c = "rgba(16,185,129,0.2)", "#10b981"
            
        risk_html = f"<span style='background:{r_bg}; color:{r_c}; padding:4px 10px; border-radius:12px; font-size:0.7rem; font-weight:700; border:1px solid {r_c}88;'>{risk}</span>"
        
        # Category styling
        cat = row['category']
        if cat == "BENIGN" or cat == "NONE":
            cat_html = f"<span style='color:#10b981; font-weight:600; font-size:0.8rem;'>🟢 Clean</span>"
        else:
            cat_html = f"<span style='background:rgba(255,255,255,0.05); color:#f9fafb; padding:4px 8px; border-radius:4px; font-size:0.7rem; font-family:monospace; border:1px solid var(--border-color);'><span style='color:#ef4444;'>🔴</span> {cat}</span>"
        
        col1, col2, col3, col4, col5, col6, col7, col8 = st.columns([1, 1, 1, 1, 1, 1, 1, 0.5])
        col1.markdown(f"<span style='font-size:0.85rem;'>{row['timestamp'][11:16] if isinstance(row['timestamp'], str) else row['timestamp']}</span>", unsafe_allow_html=True)
        col2.markdown(cat_html, unsafe_allow_html=True)
        col3.markdown(f"<span style='font-size:0.85rem;'>{row['confidence']:.2f}</span>", unsafe_allow_html=True)
        col4.markdown(risk_html, unsafe_allow_html=True)
        col5.markdown(act_html, unsafe_allow_html=True)
        sanitization = "N/A" if act == "BLOCK" or act == "ALLOW" else ("REDACTED" if act == "REDACT" else "FLAGGED")
        col6.markdown(f"<span style='font-size:0.85rem; color:var(--text-faint);'>{sanitization}</span>", unsafe_allow_html=True)
        col7.markdown("<span style='font-size:0.85rem;'>Default-LLM</span>", unsafe_allow_html=True)
        
        with col8:
            if st.button("👁️", key=f"btn_{row['tx_id']}"):
                st.session_state[f"expand_{row['tx_id']}"] = not st.session_state.get(f"expand_{row['tx_id']}", False)
                
        if st.session_state.get(f"expand_{row['tx_id']}", False):
            expl = json.loads(row['explanation_json']) if row['explanation_json'] else {}
            
            st.markdown(f"""
            <div style="background:var(--bg-card); border:1px solid var(--border-color); border-radius:8px; padding:20px; margin:10px 0 20px 0; border-top:4px solid {a_c}; box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);">
                <div style="font-family:monospace; font-size:0.9rem; line-height:1.6;">
                    <div style="color:var(--text-faint); font-weight:bold; margin-bottom:5px;">TRANSACTION DETAILS</div>
                    <div style="border-top:1px solid #374151; padding-top:10px; margin-bottom:10px;"></div>
                    <div style="display:flex; gap:40px; margin-bottom:20px;">
                        <div>
                            <div style="color:var(--text-primary);">Decision: <span style="color:{a_c}; font-weight:bold;">{act}</span></div>
                            <div style="color:var(--text-primary);">Confidence: {row['confidence']:.2f}</div>
                            <div style="color:var(--text-primary);">Risk: <span style="color:{r_c};">{row['risk_band']}</span></div>
                            <div style="color:var(--text-primary);">Policy: DEFAULT-SEC-001</div>
                        </div>
                        <div style="border-left:1px solid var(--border-color); padding-left:40px;">
                            <div style="color:var(--text-faint); font-weight:bold; margin-bottom:5px;">DETECTION EVIDENCE</div>
                            <div style="color:var(--text-secondary);">Detection: <span style="color:{r_c}; font-weight:bold;">{row['category']}</span></div>
                            <div style="color:var(--text-secondary);">Rule Score: {row['rule_score']:.2f}</div>
                            <div style="color:var(--text-secondary);">ML Score: {row['ml_score']:.2f}</div>
                        </div>
                    </div>
                    <div style="color:var(--text-faint); font-weight:bold; margin-bottom:5px;">USER PROMPT</div>
                    <div style="color:var(--text-primary); margin-bottom:20px;">"{row['original_prompt']}"</div>
                    <div style="color:var(--text-faint); font-weight:bold; margin-bottom:5px;">ENFORCEMENT</div>
                    <div style="color:{a_c}; font-weight:bold;">{'✕ Request NOT forwarded' if act == 'BLOCK' else '✓ Request forwarded'}</div>
                    <div style="color:var(--text-primary);">Backend: {row['llm_model']}</div>
                    <div style="color:var(--text-primary); margin-bottom:20px;">Invocation: {'SKIPPED' if act == 'BLOCK' else 'EXECUTED'}</div>
                    <div style="color:var(--text-faint); font-weight:bold; margin-bottom:5px;">RESPONSE</div>
                    <div style="color:{a_c if act == 'BLOCK' else '#10b981'}; font-weight:bold; margin-bottom:15px;">"{ 'SPECTRA ERROR: Action Blocked.' if act == 'BLOCK' else 'I am a local model. Here is my output...' }"</div>
                </div>
            </div>
            """, unsafe_allow_html=True)
            
            with st.expander("View Full Trace"):
                st.markdown(f"""
                <div style="font-family:monospace; font-size:0.85rem; line-height:1.6; background:rgba(0,0,0,0.2); border-radius:8px; padding:25px;">
                    <div style="color:var(--text-faint); font-weight:bold; margin-bottom:5px;">1. USER PROMPT</div>
                    <div style="border-top:1px solid #374151; padding-top:10px; margin-bottom:10px;"></div>
                    <div style="color:var(--text-primary); margin-bottom:15px;">"{row['original_prompt']}"</div>
                    <div style="color:var(--text-secondary); text-align:center; font-size:1.2rem; margin-bottom:15px;">↓</div>
                    <div style="color:var(--text-faint); font-weight:bold; margin-bottom:5px;">2. SPECTRA INGRESS</div>
                    <div style="border-top:1px solid #374151; padding-top:10px; margin-bottom:10px;"></div>
                    <div style="color:var(--text-primary);">Category: <span style="color:{r_c}; font-weight:bold;">{row['category']}</span></div>
                    <div style="color:var(--text-primary);">Confidence: {row['confidence']:.2f}</div>
                    <div style="color:var(--text-primary); margin-bottom:10px;">Risk Band: <span style="color:{r_c};">{row['risk_band']}</span></div>
                    <div style="color:var(--text-faint); font-style:italic;">Detection Evidence:</div>
                    <div style="color:var(--text-secondary); margin-left:10px;">• Rule Engine: {row['rule_score']:.2f}</div>
                    <div style="color:var(--text-secondary); margin-left:10px; margin-bottom:15px;">• ML Model: {row['ml_score']:.2f}</div>
                    <div style="color:var(--text-secondary); text-align:center; font-size:1.2rem; margin-bottom:15px;">↓</div>
                    <div style="color:var(--text-faint); font-weight:bold; margin-bottom:5px;">3. POLICY DECISION</div>
                    <div style="border-top:1px solid #374151; padding-top:10px; margin-bottom:10px;"></div>
                    <div style="color:var(--text-primary);">Action: <span style="color:{a_c}; font-weight:bold;">{act}</span></div>
                    <div style="color:var(--text-primary); margin-bottom:15px;">Policy: DEFAULT-SEC-001</div>
                    <div style="color:var(--text-secondary); text-align:center; font-size:1.2rem; margin-bottom:15px;">↓</div>
                    <div style="color:var(--text-faint); font-weight:bold; margin-bottom:5px;">4. ENFORCEMENT</div>
                    <div style="border-top:1px solid #374151; padding-top:10px; margin-bottom:10px;"></div>
                    <div style="color:{a_c}; font-weight:bold;">{'✕ Request NOT forwarded' if act == 'BLOCK' else '✓ Request forwarded'}</div>
                    <div style="color:var(--text-primary); margin-bottom:15px;">Backend invocation: {'SKIPPED' if act == 'BLOCK' else 'EXECUTED'}</div>
                    <div style="color:var(--text-secondary); text-align:center; font-size:1.2rem; margin-bottom:15px;">↓</div>
                    <div style="color:var(--text-faint); font-weight:bold; margin-bottom:5px;">5. FINAL RESPONSE</div>
                    <div style="border-top:1px solid #374151; padding-top:10px; margin-bottom:10px;"></div>
                    <div style="color:{a_c if act == 'BLOCK' else '#10b981'}; font-weight:bold; margin-bottom:15px;">"{ 'SPECTRA ERROR: Action Blocked.' if act == 'BLOCK' else 'I am a local model. Here is my output...' }"</div>
                </div>
                """, unsafe_allow_html=True)
            
        st.markdown("<hr style='margin:0 0 10px 0; border-color:var(--border-color);'>", unsafe_allow_html=True)
