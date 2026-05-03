import streamlit as st
import pandas as pd
import numpy as np

def render(df: pd.DataFrame):
    st.markdown('<div class="section-header">🎯 Scenario Simulator <span class="live-badge">Live Prediction</span></div>', unsafe_allow_html=True)
    
    model = st.session_state.get("deployed_model")
    feature_cols = st.session_state.get("deployed_features")
    target_name = st.session_state.get("deployed_target")
    
    if not model or not feature_cols:
        st.warning("⚠️ Please train and deploy an engine first in the Model Lab.")
        return

    if target_name == "Clusters":
        st.info("ℹ️ A Clustering Engine is currently deployed. Scenario simulation (what-if analysis) is only available for predictive Classification or Regression engines. Please train a Category Prediction or Value Forecast model to use this simulator.")
        return

    col_sliders, col_pred = st.columns([2, 1])

    with col_sliders:
        st.markdown("Adjust the market variables below. The active algorithms will instantly project the outcome.")
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.subheader(f"🔮 Predictive Simulation: {target_name}")
        
        inputs = {}
        
        price_cols = [c for c in feature_cols if c in ["Open_price", "High_price", "Low_price", "Close_price"]]
        market_cols = [c for c in feature_cols if c in ["Trading_volume", "Market_cap", "PE_Ratio", "Dividend_Yield"]]
        sentiment_cols = [c for c in feature_cols if c in ["Volatility", "Sentiment_Score"]]
        other_cols = [c for c in feature_cols if c not in price_cols + market_cols + sentiment_cols]
        
        def render_section(title, cols):
            if not cols: return
            st.markdown(f'<div style="font-size:10px;color:#6b7280;letter-spacing:.1em;text-transform:uppercase;font-weight:600;border-top:0.5px solid #1f2937;padding-top:8px;margin:14px 0 8px">{title}</div>', unsafe_allow_html=True)
            for col in cols:
                if pd.api.types.is_numeric_dtype(df[col]):
                    min_v = float(df[col].min())
                    max_v = float(df[col].max())
                    mean_v = float(df[col].mean())
                    inputs[col] = st.slider(col.replace("_", " ").title(), min_value=min_v, max_value=max_v, value=mean_v, key=f"sim_{col}")
                else:
                    options = df[col].unique().tolist()
                    inputs[col] = st.selectbox(col.title(), options, key=f"sim_{col}")

        render_section("PRICE INPUTS", price_cols)
        render_section("MARKET INPUTS", market_cols)
        render_section("SENTIMENT INPUTS", sentiment_cols)
        render_section("OTHER INPUTS", other_cols)
        
        st.markdown('</div>', unsafe_allow_html=True)

    # Real-time Prediction Logic
    input_df = pd.DataFrame([inputs])
    try:
        prediction = model.predict(input_df)[0]
    except Exception as e:
        st.error("Prediction failed. The deployed engine may not support real-time prediction.")
        return

    is_numeric = False
    if target_name in df.columns:
        if pd.api.types.is_numeric_dtype(df[target_name]):
            is_numeric = True

    confidence = 1.0
    probs = None
    classes = None
    if hasattr(model, "predict_proba"):
        try:
            probas = model.predict_proba(input_df)[0]
            confidence = max(probas)
            probs = probas
            classes = model.classes_
        except:
            pass

    with col_pred:
        pred_value = f"{prediction:,.2f}" if is_numeric else str(prediction)
        
        st.markdown("""
        <div style="position:sticky;top:1rem;background:#0f172a;border:1px solid #1d4ed8;border-radius:10px;padding:20px;text-align:center">
            <div style="color:#60a5fa;font-size:10px;letter-spacing:.1em;text-transform:uppercase;font-weight:600">● LIVE PREDICTION</div>
            <div style="color:#34d399;font-size:32px;font-weight:700;font-family:monospace;margin:10px 0">{PREDICTION_VALUE}</div>
            <div style="color:#6b7280;font-size:12px">Engine confidence: {CONF}%</div>
        </div>
        """.format(PREDICTION_VALUE=pred_value, CONF=round(confidence*100,1)), unsafe_allow_html=True)
        
        if probs is not None and classes is not None:
            st.markdown("<br>", unsafe_allow_html=True)
            indices = np.argsort(probs)[::-1][:4]
            top_classes = [classes[i] for i in indices]
            top_probs = [probs[i] for i in indices]
            
            for cls_name, prob in zip(top_classes, top_probs):
                prob_pct = round(prob * 100, 1)
                st.markdown(f"""
                <div style="margin-bottom:8px">
                    <div style="display:flex;justify-content:space-between;font-size:11px;color:#9ca3af;margin-bottom:2px">
                        <span>{cls_name}</span>
                        <span>{prob_pct}%</span>
                    </div>
                    <div style="height:6px;background:#1e293b;border-radius:3px;overflow:hidden">
                        <div style="height:100%;width:{prob_pct}%;background:#3b82f6"></div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
