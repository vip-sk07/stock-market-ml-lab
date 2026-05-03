import streamlit as st

def init_state():
    """Initialize all session state keys used across the app."""
    defaults = {
        "classifier_artifact": None,
        "regressor_artifact": None,
        "clusterer_artifact": None,
        "prediction_history": [],
        "dataframe": None,
        "feature_cols": [],
        "le_map": {},  # For label encoders
        "scaler": None,
        "trained_models": {}, # For comparison mode
    }
    for key, val in defaults.items():
        st.session_state.setdefault(key, val)
