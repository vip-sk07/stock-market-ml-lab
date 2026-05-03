import streamlit as st
import numpy as np
import pandas as pd
from styles import metric_row

def render(df: pd.DataFrame):
    st.markdown('<div class="section-header">📊 Market Data Explorer</div>', unsafe_allow_html=True)
    
    # Professional Style Metric Row
    metric_row({
        "Dataset Rows": ("Dataset Rows", f"{len(df):,}", "Active Data", True),
        "Features": ("Features", len(df.columns), "Input Dims", True),
        "Numeric": ("Numeric", len(df.select_dtypes(include=np.number).columns), "Continuous", True),
        "Categorical": ("Categorical", len(df.select_dtypes(exclude=np.number).columns), "Discrete", True),
    })

    st.markdown('<div style="height: 30px;"></div>', unsafe_allow_html=True)

    left, right = st.columns([2, 1])
    with left:
        st.subheader("High-Density Data Stream")
        st.dataframe(df.head(100), width="stretch")
    with right:
        st.subheader("Data Quality Audit")
        quality_rows = []
        for col in df.columns:
            null_pct = df[col].isnull().mean() * 100
            dtype = str(df[col].dtype)
            n_unique = df[col].nunique()
            if pd.api.types.is_numeric_dtype(df[col]):
                skew = df[col].skew()
                if abs(skew) < 0.5:  tag = "normal"
                elif abs(skew) < 1:  tag = "mild skew"
                else:                tag = "skewed"
            else:
                tag = "categorical"
            quality_rows.append({
                "Column": col, "Type": dtype, "Nulls %": f"{null_pct:.1f}%",
                "Unique": n_unique, "Profile": tag
            })
        
        q_df = pd.DataFrame(quality_rows)
        
        def style_profile(val):
            colors = {
                "normal":       "background:#14532d;color:#4ade80",
                "categorical":  "background:#1e3a5f;color:#60a5fa",
                "mild skew":    "background:#451a03;color:#fbbf24",
                "skewed":       "background:#4c0519;color:#f87171",
            }
            return colors.get(val, "")
        
        st.dataframe(q_df.style.map(style_profile, subset=["Profile"]),
                     width="stretch", height=320)

    with st.expander("Feature Meta-Summary", expanded=True):
        summary = pd.DataFrame(
            {
                "dtype": df.dtypes.astype(str),
                "non_null": df.notna().sum(),
                "unique": df.nunique(),
            }
        )
        st.dataframe(summary, width="stretch")

    st.markdown("### 🤖 Automated Feature Engineering")
    if st.button("Generate AI Features", key="gen_features"):
        with st.spinner("Generating features..."):
            from utils.preprocessing import generate_automated_features
            df_enhanced = generate_automated_features(df)
            st.session_state["dataframe"] = df_enhanced
            st.success(f"Generated {len(df_enhanced.columns) - len(df.columns)} new features!")
            st.rerun()

    st.markdown("### 📡 Real-Time Data Integration")
    ticker = st.text_input("Enter Stock Ticker (e.g., AAPL)", key="ticker")
    if st.button("Fetch Live Data", key="fetch_live"):
        if ticker:
            with st.spinner("Fetching live data..."):
                try:
                    import yfinance as yf
                except ImportError:
                    st.error("The `yfinance` package is not installed. Run: `pip install yfinance` inside your venv.")
                    return
                try:
                    data = yf.download(ticker, period="1mo", interval="1d")
                    data.reset_index(inplace=True)
                    st.session_state["dataframe"] = data
                    st.success(f"Fetched live data for {ticker}")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error fetching data: {str(e)}")
        else:
            st.warning("Please enter a ticker symbol.")
