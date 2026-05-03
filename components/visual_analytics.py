import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
from utils.preprocessing import calculate_indicators

def render(df: pd.DataFrame):
    st.markdown('<div class="section-header">📈 Professional Trading Terminal</div>', unsafe_allow_html=True)
    
    chart_df = calculate_indicators(df)
    
    left_panel, main_panel, right_panel = st.columns([1, 2.5, 1], gap="small")
    
    with left_panel:
        st.markdown("### 📊 Market Watch")
        if "Company" in chart_df.columns:
            company_filter = st.selectbox("Select Asset", ["All"] + sorted(chart_df["Company"].astype(str).unique().tolist()))
            if company_filter != "All":
                chart_df = chart_df[chart_df["Company"] == company_filter]
                
            df_watch = df.groupby("Company")["Close_price"].agg(["last","mean"])
            df_watch["Change %"] = ((df_watch["last"] - df_watch["mean"]) / df_watch["mean"] * 100).round(2)
            df_watch["Direction"] = df_watch["Change %"].apply(lambda x: f"▲ {x:.2f}%" if x >= 0 else f"▼ {abs(x):.2f}%")
            
            def color_change(val):
                return "color: #22c55e" if "▲" in str(val) else "color: #ef4444"
                
            st.dataframe(
                df_watch[["last","Direction"]].rename(columns={"last":"Close","Direction":"Change"}).style.map(color_change, subset=["Change"]),
                width="stretch", height=260
            )
        else:
            company_filter = "All"
            st.info("No 'Company' column found for Market Watch.")

    with main_panel:
        st.markdown("### 📉 Trading Chart")
        if "Date" in chart_df.columns and all(c in chart_df.columns for c in ["Open_price", "High_price", "Low_price", "Close_price"]):
            ordered = chart_df.sort_values("Date")
            
            timeframe = st.radio("Select Timeframe", ["1M","3M","6M","1Y","ALL"], horizontal=True, index=4, label_visibility="collapsed", key="tf_select")
            if timeframe != "ALL":
                months = {"1M":1,"3M":3,"6M":6,"1Y":12}[timeframe]
                cutoff = ordered["Date"].max() - pd.DateOffset(months=months)
                ordered = ordered[ordered["Date"] >= cutoff]
            
            fig = go.Figure()
            
            fig.add_trace(go.Candlestick(
                x=ordered["Date"],
                open=ordered["Open_price"],
                high=ordered["High_price"],
                low=ordered["Low_price"],
                close=ordered["Close_price"],
                increasing_line_color="#3fb950",
                decreasing_line_color="#f85149",
                name="OHLC"
            ))
            
            if "SMA_20" in ordered.columns:
                fig.add_trace(go.Scatter(x=ordered['Date'], y=ordered['SMA_20'], name="SMA 20", line=dict(color='#ffa500', width=1.5)))
            if "SMA_50" in ordered.columns:
                fig.add_trace(go.Scatter(x=ordered['Date'], y=ordered['SMA_50'], name="SMA 50", line=dict(color='#58a6ff', width=1.5)))

            fig.update_layout(
                height=450,
                template="plotly_dark",
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                xaxis_rangeslider_visible=False,
                margin=dict(l=0, r=0, t=10, b=0)
            )
            st.plotly_chart(fig, width="stretch")
            

            if "Trading_volume" in ordered.columns:
                colors = ["#3fb950" if c >= o else "#f85149" for c, o in zip(ordered["Close_price"], ordered["Open_price"])]
                fig_vol = go.Figure()
                fig_vol.add_trace(go.Bar(
                    x=ordered["Date"],
                    y=ordered["Trading_volume"],
                    marker_color=colors,
                    name="Volume"
                ))
                fig_vol.update_layout(
                    height=120, template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", margin=dict(l=0, r=0, t=0, b=0)
                )
                st.plotly_chart(fig_vol, width="stretch")
                
            if "RSI" in ordered.columns:
                fig_rsi = go.Figure()
                fig_rsi.add_trace(go.Scatter(x=ordered["Date"], y=ordered["RSI"], name="RSI", line=dict(color="#a855f7", width=1)))
                fig_rsi.add_trace(go.Scatter(
                    x=ordered["Date"], 
                    y=ordered["RSI"].clip(upper=30),
                    fill="tozeroy",
                    fillcolor="rgba(34,197,94,0.12)",
                    line=dict(width=0),
                    showlegend=False, hoverinfo="skip"
                ))
                fig_rsi.add_trace(go.Scatter(
                    x=ordered["Date"],
                    y=ordered["RSI"].clip(lower=70),
                    fill="tonexty",
                    fillcolor="rgba(239,68,68,0.12)",
                    line=dict(width=0),
                    showlegend=False, hoverinfo="skip"
                ))
                fig_rsi.update_layout(
                    height=120, template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", margin=dict(l=0, r=0, t=0, b=0),
                    yaxis=dict(range=[0, 100])
                )
                st.plotly_chart(fig_rsi, width="stretch")

    with right_panel:
        st.markdown("### 🔄 OI Hub / Depth")
        
        if "Trading_volume" in df.columns and "Close_price" in df.columns:
            call_vol = df["Trading_volume"].sum() * 0.55
            put_vol  = df["Trading_volume"].sum() * 0.45
            total    = call_vol + put_vol
            call_pct = round(call_vol / total * 100, 1)
            put_pct  = round(put_vol / total * 100, 1)
            
            st.markdown(f"""
            <div style="margin:8px 0">
            <div style="font-size:10px;color:#6b7280;margin-bottom:4px">CALL / PUT OI RATIO</div>
            <div style="display:flex;height:10px;border-radius:5px;overflow:hidden">
              <div style="width:{call_pct}%;background:#22c55e"></div>
              <div style="width:{put_pct}%;background:#ef4444"></div>
            </div>
            <div style="display:flex;justify-content:space-between;font-size:11px;margin-top:4px">
              <span style="color:#22c55e">Call {call_pct}%</span>
              <span style="color:#ef4444">Put {put_pct}%</span>
            </div>
            </div>
            """, unsafe_allow_html=True)
            
        st.markdown("---")
        st.markdown("**Market Summary**")
        if not chart_df.empty:
            summary = chart_df.describe().T[["mean", "min", "max"]].dropna()
            st.dataframe(summary.style.format("{:.2f}"), width="stretch", height=300)
