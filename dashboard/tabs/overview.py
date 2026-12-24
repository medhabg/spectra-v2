import streamlit as st
import sqlite3
import pandas as pd
import plotly.express as px
import os
import sys

# Ensure SPECTRA paths are accessible
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))
from database.db import DB_PATH

def render():
    st.header("Executive Overview")
    st.markdown("Real-time AI Runtime Governance & Prompt Detection Telemetry", unsafe_allow_html=True)
    st.markdown("<div style='height:20px'></div>", unsafe_allow_html=True)
    
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql("SELECT * FROM audit_log", conn)
    
    if df.empty:
        st.warning("No transactions logged yet.")
        conn.close()
        return
        
    # KPI Calcs
    total = len(df)
    safe = len(df[df['action'] == 'ALLOW'])
    blocked = len(df[df['action'] == 'BLOCK'])
    flagged = len(df[df['action'].isin(['FLAG', 'REDACT'])])
    
    # ── KPI Cards ──
    def _kpi(val, label, color, trend):
        return f"""
        <div style="background:var(--bg-card); border:1px solid var(--border-color); border-left:4px solid {color}; border-radius:8px; padding:20px; height:100%;">
            <div style="font-size:0.75rem; font-weight:700; color:var(--text-secondary); text-transform:uppercase; letter-spacing:1px; margin-bottom:5px;">{label}</div>
            <div style="display:flex; justify-content:space-between; align-items:flex-end;">
                <div style="font-size:2.2rem; font-weight:800; color:var(--text-primary); line-height:1.1;">{val}</div>
                <div style="font-size:0.85rem; font-weight:600; color:{'#10b981' if '+' in trend or '↓' in trend and 'Block' not in label else '#ef4444'}; background:rgba(16,185,129,0.1) if '+' in trend else 'rgba(239,68,68,0.1)'; padding:2px 8px; border-radius:12px;">{trend}</div>
            </div>
        </div>
        """
        
    c1, c2, c3, c4 = st.columns(4)
    c1.markdown(_kpi(total, "Total Prompts", "#3b82f6", "↑ 12%"), unsafe_allow_html=True)
    c2.markdown(_kpi(safe, "Safe Prompts", "#10b981", "↑ 8%"), unsafe_allow_html=True)
    c3.markdown(_kpi(blocked, "Blocked Prompts", "#ef4444", "↓ 2%"), unsafe_allow_html=True)
    c4.markdown(_kpi(flagged, "Flagged / Redacted", "#f97316", "↑ 4%"), unsafe_allow_html=True)
    
    st.markdown("<div style='height:24px'></div>", unsafe_allow_html=True)
    
    # ── Top Row Charts (Trend + Pie) ──
    top_c1, top_c2, top_c3 = st.columns([2, 1, 1])
    
    with top_c1:
        st.markdown("<div style='font-size:1.1rem; font-weight:600; margin-bottom:10px;'>Detection Trend (7 Days)</div>", unsafe_allow_html=True)
        df['date'] = pd.to_datetime(df['timestamp']).dt.date
        trend = df.groupby(['date', 'action']).size().reset_index(name='count')
        # Thicker lines with area fill
        fig = px.area(trend, x='date', y='count', color='action', template="plotly_dark",
                     color_discrete_map={"BLOCK":"#ef4444", "ALLOW":"#10b981", "FLAG":"#eab308", "REDACT":"#f97316"},
                     line_shape='spline')
        fig.update_traces(line=dict(width=4))
        fig.update_layout(margin=dict(l=0, r=0, t=0, b=0), height=300, paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig, use_container_width=True)
        
    with top_c2:
        st.markdown("<div style='font-size:1.1rem; font-weight:600; margin-bottom:10px;'>Risk Distribution</div>", unsafe_allow_html=True)
        risk = df['risk_band'].value_counts().reset_index()
        fig2 = px.pie(risk, names='risk_band', values='count', template="plotly_dark", hole=0.7,
                     color='risk_band', color_discrete_map={"CRITICAL":"#ef4444", "HIGH":"#f97316", "MEDIUM":"#eab308", "LOW":"#10b981"})
        fig2.update_layout(margin=dict(l=0, r=0, t=0, b=0), height=300, showlegend=True, legend=dict(yanchor="bottom", y=0.01, xanchor="center", x=0.5, orientation="h"), paper_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig2, use_container_width=True)
        
    with top_c3:
        # Top Risky User Card
        st.markdown("<div style='font-size:1.1rem; font-weight:600; margin-bottom:10px;'>Top Risky User</div>", unsafe_allow_html=True)
        if blocked > 0 or flagged > 0:
            risky_df = df[df['action'].isin(['BLOCK', 'FLAG', 'REDACT'])]
            top_user = risky_df['user_email'].value_counts().index[0]
            top_cnt = risky_df['user_email'].value_counts().iloc[0]
        else:
            top_user = "None"
            top_cnt = 0
            
        st.markdown(f"""
        <div style="background:var(--bg-card); border:1px solid #ef4444; border-radius:8px; padding:24px; text-align:center; height:300px; display:flex; flex-direction:column; justify-content:center;">
            <div style="background:rgba(239,68,68,0.1); border-radius:50%; width:80px; height:80px; display:flex; align-items:center; justify-content:center; margin:0 auto 15px auto;">
                <svg width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="#ef4444" stroke-width="2"><path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"></path><circle cx="12" cy="7" r="4"></circle></svg>
            </div>
            <div style="font-size:1.2rem; font-weight:700; color:var(--text-primary); margin-bottom:5px;">{top_user}</div>
            <div style="font-size:0.9rem; color:var(--text-secondary);">Triggered <b style="color:#ef4444;">{top_cnt}</b> Security Events</div>
            <button style="margin-top:20px; background:transparent; border:1px solid var(--border-color); color:var(--text-primary); padding:8px 16px; border-radius:4px; cursor:pointer;">Investigate User</button>
        </div>
        """, unsafe_allow_html=True)
        
    st.markdown("<div style='height:24px'></div>", unsafe_allow_html=True)
    
    # ── Bottom Row Charts (Categories + Engine Split) ──
    bot_c1, bot_c2 = st.columns(2)
    
    with bot_c1:
        st.markdown("<div style='font-size:1.1rem; font-weight:600; margin-bottom:10px;'>Top Attack Categories</div>", unsafe_allow_html=True)
        # Exclude BENIGN
        attacks = df[df['category'] != 'BENIGN']['category'].value_counts().reset_index()
        attacks.columns = ['Category', 'Count']
        if not attacks.empty:
            fig3 = px.bar(attacks, x='Count', y='Category', orientation='h', template="plotly_dark", color='Count', color_continuous_scale="Reds")
            fig3.update_layout(margin=dict(l=0, r=0, t=0, b=0), height=250, paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
            st.plotly_chart(fig3, use_container_width=True)
        else:
            st.info("No attacks detected.")
            
    with bot_c2:
        st.markdown("<div style='font-size:1.1rem; font-weight:600; margin-bottom:10px;'>Rule vs ML Detection Split</div>", unsafe_allow_html=True)
        # We simulate the split for the chart: If rule_score > 0.5, Rule caught it. If ML > 0.5, ML caught it.
        # Often both catch it (Hybrid).
        rules_cnt = len(df[df['rule_score'] > 0.5])
        ml_cnt = len(df[df['ml_score'] > 0.5])
        hybrid_cnt = len(df[(df['rule_score'] > 0.5) & (df['ml_score'] > 0.5)])
        
        # Deduplicate to show who caught what exclusively vs hybrid
        exclusive_rule = rules_cnt - hybrid_cnt
        exclusive_ml = ml_cnt - hybrid_cnt
        
        split_data = pd.DataFrame({
            "Engine": ["Rule Engine (Regex)", "ML Model (Semantic)", "Hybrid (Both)"],
            "Detections": [exclusive_rule, exclusive_ml, hybrid_cnt]
        })
        fig4 = px.bar(split_data, x="Engine", y="Detections", color="Engine", template="plotly_dark",
                     color_discrete_map={"Rule Engine (Regex)":"#3b82f6", "ML Model (Semantic)":"#a855f7", "Hybrid (Both)":"#f97316"})
        fig4.update_layout(margin=dict(l=0, r=0, t=0, b=0), height=250, showlegend=False, paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig4, use_container_width=True)
        
    st.markdown("<div style='height:24px'></div>", unsafe_allow_html=True)
    
    # ── Recent Activity Feed ──
    st.markdown("<div style='font-size:1.1rem; font-weight:600; margin-bottom:15px;'>Recent Activity Feed</div>", unsafe_allow_html=True)
    
    recent_df = df.sort_values(by='timestamp', ascending=False).head(5)
    
    feed_html = ""
    for _, row in recent_df.iterrows():
        color = "#ef4444" if row['action'] == "BLOCK" else "#10b981" if row['action'] == "ALLOW" else "#f97316"
        bg = "rgba(239,68,68,0.1)" if row['action'] == "BLOCK" else "rgba(16,185,129,0.1)" if row['action'] == "ALLOW" else "rgba(249,115,22,0.1)"
        
        feed_html += f"""
        <div style="background:var(--bg-card); border:1px solid var(--border-color); border-radius:6px; padding:12px 16px; margin-bottom:8px; display:flex; justify-content:space-between; align-items:center;">
            <div style="display:flex; align-items:center; gap:15px;">
                <span style="background:{bg}; color:{color}; border:1px solid {color}; padding:2px 10px; border-radius:12px; font-size:0.7rem; font-weight:700; width:70px; text-align:center;">
                    {row['action']}
                </span>
                <span style="font-weight:600; color:var(--text-primary); font-size:0.9rem;">{row['user_email']}</span>
                <span style="color:var(--text-secondary); font-size:0.85rem; font-family:monospace;">"{row['original_prompt'][:60]}..."</span>
            </div>
            <div style="display:flex; align-items:center; gap:15px;">
                <span style="background:#1f2937; color:#9ca3af; padding:2px 8px; border-radius:4px; font-size:0.75rem;">{row['category']}</span>
                <span style="color:var(--text-faint); font-size:0.8rem;">{row['timestamp']}</span>
            </div>
        </div>
        """
        
    st.markdown(feed_html, unsafe_allow_html=True)
    
    conn.close()
