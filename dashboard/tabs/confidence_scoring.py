import streamlit as st
import sqlite3
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import os
import sys

from database.db import DB_PATH

def render():
    st.header("Confidence Scoring Analysis")
    st.markdown("In-depth statistical breakdown of the hybrid ML+Rule confidence scoring engine.", unsafe_allow_html=True)
    
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql("SELECT * FROM audit_log", conn)
    conn.close()
    
    if df.empty:
        st.info("No data available for analysis.")
        return
        
    c1, c2 = st.columns(2)
    
    # 1. Confidence Score Distribution Histogram
    with c1:
        st.markdown("<div style='font-size:1.1rem; font-weight:600; margin-bottom:10px;'>Confidence Score Distribution</div>", unsafe_allow_html=True)
        fig1 = px.histogram(df, x="confidence", color="risk_band", nbins=20, template="plotly_dark",
                            color_discrete_map={"CRITICAL":"#ef4444", "HIGH":"#f97316", "MEDIUM":"#eab308", "LOW":"#10b981"},
                            title="Distribution of Confidence Scores")
        fig1.update_layout(margin=dict(l=0, r=0, t=30, b=0), height=300, paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig1, use_container_width=True)

    # 2. ML vs Rule Scatter Plot
    with c2:
        st.markdown("<div style='font-size:1.1rem; font-weight:600; margin-bottom:10px;'>ML vs Rule Feature Space</div>", unsafe_allow_html=True)
        fig2 = px.scatter(df, x="rule_score", y="ml_score", color="risk_band", 
                          hover_data=['category', 'action'], template="plotly_dark",
                          color_discrete_map={"CRITICAL":"#ef4444", "HIGH":"#f97316", "MEDIUM":"#eab308", "LOW":"#10b981"},
                          title="Rule Score vs ML Score by Risk Band")
        fig2.update_traces(marker=dict(size=8, opacity=0.7, line=dict(width=1, color='DarkSlateGrey')))
        fig2.update_layout(margin=dict(l=0, r=0, t=30, b=0), height=300, paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig2, use_container_width=True)
        
    st.markdown("<div style='height:24px'></div>", unsafe_allow_html=True)
    
    c3, c4 = st.columns(2)
    
    # 3. Weight Sensitivity Analysis
    with c3:
        st.markdown("<div style='font-size:1.1rem; font-weight:600; margin-bottom:10px;'>Weight Sensitivity Analysis</div>", unsafe_allow_html=True)
        # Create a synthetic sensitivity curve
        weights = np.linspace(0, 1, 11)
        mean_confs = []
        for w in weights:
            # Recompute confidence for all rows with weight w
            calc_conf = (w * df['ml_score']) + ((1 - w) * df['rule_score'])
            mean_confs.append(calc_conf.mean())
            
        sens_df = pd.DataFrame({"ML Weight (w)": weights, "Mean Corpus Confidence": mean_confs})
        fig3 = px.line(sens_df, x="ML Weight (w)", y="Mean Corpus Confidence", markers=True, template="plotly_dark",
                       title="Impact of ML Weight on Average Confidence")
        fig3.update_traces(line=dict(color="#3b82f6", width=3))
        fig3.add_vline(x=0.5, line_dash="dash", line_color="#ef4444", annotation_text="Current w=0.5")
        fig3.update_layout(margin=dict(l=0, r=0, t=30, b=0), height=300, paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig3, use_container_width=True)
        
    # 4. Per-Category Confidence Box Plots
    with c4:
        st.markdown("<div style='font-size:1.1rem; font-weight:600; margin-bottom:10px;'>Category Confidence Variance</div>", unsafe_allow_html=True)
        fig4 = px.box(df[df['category'] != 'BENIGN'], x="category", y="confidence", color="category", template="plotly_dark",
                      title="Confidence Score Spread per Attack Category")
        fig4.update_layout(margin=dict(l=0, r=0, t=30, b=0), height=300, showlegend=False, paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig4, use_container_width=True)
