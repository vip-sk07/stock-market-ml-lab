import streamlit as st
import pandas as pd
from styles import metric_row

def render(df: pd.DataFrame):
    st.markdown('<div class="section-header">ℹ️ System Architecture & Meta-Data</div>', unsafe_allow_html=True)
    
    st.markdown("""
    ### Advanced Market Synthesis Lab
    This terminal integrates deep learning pipelines with high-density market visualizations to provide actionable predictive intelligence.
    
    **Architectural Pillars:**
    - **Modular Processing**: Decoupled components for data, visuals, and modeling.
    - **Real-Time Engine**: Instantaneous prediction feedback loops.
    - **Syllabus Alignment**: Support for all major ML paradigms (Regression, Classification, Clustering).
    """)

    with st.expander("System Telemetry", expanded=True):
        st.json({
            "Engine": "Streamlit 1.32.0+",
            "Data Pipeline": "Scikit-Learn 1.3.0",
            "Visualization": "Plotly GL Engine",
            "Model Registry": {
                "Classification": "Active" if "clf_model" in st.session_state else "Pending",
                "Regression": "Active" if "reg_model" in st.session_state else "Pending",
            }
        })
        
    st.markdown("### Dataset Features")
    st.dataframe(pd.DataFrame({
        "Feature": df.columns,
        "Type": df.dtypes.astype(str),
        "Sample": [str(x) for x in df.iloc[0].values]
    }), width="stretch")
