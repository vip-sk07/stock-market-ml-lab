import streamlit as st
import pandas as pd
from pathlib import Path

# Import Utilities
from utils.state import init_state
from utils.preprocessing import load_data
from styles import apply_styles

# Import Components
from components import data_explorer, visual_analytics, model_lab, scenario_sim, system_info

# Configuration
DEFAULT_DATASET = Path("../Dataset/Stock-Market-Dataset.csv")

def main():
    st.set_page_config(
        page_title="Market ML Lab | Professional Terminal",
        page_icon="📈",
        layout="wide",
    )
    
    # Initialize State & Styles
    init_state()
    apply_styles()
    
    # Sidebar Navigation
    st.sidebar.markdown('<h1 style="color: #58a6ff; font-weight: 800; font-size: 1.5rem;">TERMINAL HUB</h1>', unsafe_allow_html=True)
    
    # Data Source Handling
    uploaded_file = st.sidebar.file_uploader("Upload Market Data", type=["csv"])
    if uploaded_file:
        df = load_data(uploaded_file)
    else:
        if DEFAULT_DATASET.exists():
            df = load_data(str(DEFAULT_DATASET))
        else:
            st.error("⚠️ Local dataset not found. Please upload a CSV.")
            st.stop()
            
    st.session_state["dataframe"] = df

    # Page Definitions
    nav_items = [
        ("Data Explorer", "📊"),
        ("Visual Analytics", "📈"),
        ("Model Laboratory", "🔍"),
        ("Scenario Simulator", "🎯"),
        ("System Info", "ℹ️"),
    ]
    
    model_status = {
        "Data Explorer":    True,
        "Visual Analytics": st.session_state.get("dataframe") is not None,
        "Model Laboratory": (st.session_state.get("reg_model") is not None or
                              st.session_state.get("clf_model") is not None),
        "Scenario Simulator": (st.session_state.get("reg_model") is not None or
                                 st.session_state.get("clf_model") is not None),
        "System Info": True,
    }

    if "current_page" not in st.session_state:
        st.session_state["current_page"] = "📊 Data Explorer"

    st.sidebar.markdown('<p style="color: #8b949e; font-size: 0.8rem; font-weight: 600; margin-bottom: 10px; margin-top: 20px;">NAVIGATION</p>', unsafe_allow_html=True)
    for name, icon in nav_items:
        col1, col2 = st.sidebar.columns([0.85, 0.15])
        label = f"{icon} {name}"
        if col1.button(label, key=f"nav_{name}", width="stretch"):
            st.session_state["current_page"] = label
        
        dot_color = "#22c55e" if model_status.get(name) else "#374151"
        col2.markdown(f'<div style="margin-top:10px;"><span style="display:inline-block;width:7px;height:7px;border-radius:50%;background:{dot_color};vertical-align:middle"></span></div>', unsafe_allow_html=True)

    page = st.session_state["current_page"]

    # Global Header
    st.markdown("""
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 2rem;">
            <div>
                <h1 class="main-header" style="margin: 0;">Stock Market ML Lab</h1>
                <p style="color: #8b949e; margin: 0; font-size: 0.9rem;">PROFESSIONAL ANALYTICS TERMINAL • SYLLABUS v4.0</p>
            </div>
            <div style="background: rgba(35, 134, 54, 0.1); padding: 8px 16px; border-radius: 20px; border: 1px solid rgba(35, 134, 54, 0.3); display: flex; align-items: center; gap: 8px;">
                <div class="live-badge" style="width: 8px; height: 8px; padding: 0; border-radius: 50%;"></div>
                <span style="color: #3fb950; font-weight: 700; font-size: 0.8rem;">ENGINE ONLINE</span>
            </div>
        </div>
    """, unsafe_allow_html=True)

    # Route to Components
    if page == "📊 Data Explorer":
        data_explorer.render(df)
    elif page == "📈 Visual Analytics":
        visual_analytics.render(df)
    elif page == "🔍 Model Laboratory":
        model_lab.render(df)
    elif page == "🎯 Scenario Simulator":
        scenario_sim.render(df)
    elif page == "ℹ️ System Info":
        system_info.render(df)

if __name__ == "__main__":
    main()
