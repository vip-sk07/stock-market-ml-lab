import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px


def _compute_scores(df: pd.DataFrame) -> pd.DataFrame:
    """Compute a composite Bullish Score for every company."""
    rows = []
    for company, grp in df.groupby("Company"):
        total = len(grp)
        bullish_pct = (grp["Trend_type"] == "Bullish").sum() / total
        bearish_pct = (grp["Trend_type"] == "Bearish").sum() / total
        stable_pct  = (grp["Trend_type"] == "Stable").sum()  / total

        avg_sentiment = grp["Sentiment_Score"].mean() if "Sentiment_Score" in grp else 0.5
        avg_volatility = grp["Volatility"].mean() if "Volatility" in grp else 0.5

        # Price growth: % change from first to last Close_price
        if "Close_price" in grp.columns and len(grp) >= 2:
            sorted_grp = grp.sort_values("Date") if "Date" in grp.columns else grp
            price_growth = (sorted_grp["Close_price"].iloc[-1] - sorted_grp["Close_price"].iloc[0]) / (sorted_grp["Close_price"].iloc[0] + 1e-9)
        else:
            price_growth = 0.0

        sector = grp["Sector"].iloc[0] if "Sector" in grp.columns else "Unknown"

        rows.append({
            "Company": company,
            "Sector": sector,
            "Bullish %": round(bullish_pct * 100, 1),
            "Bearish %": round(bearish_pct * 100, 1),
            "Stable %":  round(stable_pct  * 100, 1),
            "Avg Sentiment": round(avg_sentiment, 3),
            "Avg Volatility": round(avg_volatility, 4),
            "Price Growth %": round(price_growth * 100, 2),
            # Composite: bullish weight + sentiment + growth - volatility penalty
            "_score": (bullish_pct * 0.40) + (avg_sentiment * 0.30) + (min(max(price_growth, -1), 1) * 0.20) + ((1 - min(avg_volatility, 1)) * 0.10),
        })

    scores = pd.DataFrame(rows).sort_values("_score", ascending=False).reset_index(drop=True)
    scores["Rank"] = scores.index + 1
    return scores


def render(df: pd.DataFrame):
    st.markdown('<div class="section-header">💡 Smart Stock Recommender</div>', unsafe_allow_html=True)

    if "Company" not in df.columns or "Trend_type" not in df.columns:
        st.error("Dataset must contain 'Company' and 'Trend_type' columns for recommendations.")
        return

    scores = _compute_scores(df)
    companies = sorted(scores["Company"].tolist())
    sectors   = ["All Sectors"] + sorted(scores["Sector"].unique().tolist())

    # ── Controls ──────────────────────────────────────────────
    c1, c2 = st.columns([1, 1])
    with c1:
        selected = st.selectbox("🔍 Select a company you are considering", companies, key="rec_company")
    with c2:
        sector_filter = st.selectbox("🏭 Filter recommendations by sector", sectors, key="rec_sector")

    selected_row = scores[scores["Company"] == selected].iloc[0]
    selected_score = selected_row["_score"]
    selected_sector = selected_row["Sector"]

    # ── Selected Company Card ──────────────────────────────────
    st.markdown("---")
    st.markdown(f"### 📊 {selected} — Current Analysis")

    bullish_val = selected_row["Bullish %"]
    growth_val  = selected_row["Price Growth %"]
    sentiment_val = selected_row["Avg Sentiment"]
    volatility_val = selected_row["Avg Volatility"]

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Bullish Trend",   f"{bullish_val:.1f}%",  f"Rank #{int(selected_row['Rank'])} overall")
    col2.metric("Price Growth",    f"{growth_val:+.2f}%",   "Since first record")
    col3.metric("Sentiment Score", f"{sentiment_val:.3f}",  "Higher = more positive")
    col4.metric("Avg Volatility",  f"{volatility_val:.4f}", "Lower = more stable")

    # Bullish/Bearish/Stable bar for selected
    fig_selected = go.Figure()
    for label, color, key in [("Bullish", "#3fb950", "Bullish %"),
                                ("Bearish", "#f85149", "Bearish %"),
                                ("Stable",  "#58a6ff", "Stable %")]:
        fig_selected.add_trace(go.Bar(
            name=label, x=[label], y=[selected_row[key]],
            marker_color=color, width=0.4
        ))
    fig_selected.update_layout(
        height=200, barmode="group", showlegend=True,
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=0, r=0, t=10, b=0),
        yaxis=dict(title="% of records", color="#8b949e"),
        xaxis=dict(color="#8b949e"),
        legend=dict(orientation="h", yanchor="bottom", y=1.02)
    )
    st.plotly_chart(fig_selected, width="stretch")

    # ── Recommendations ────────────────────────────────────────
    st.markdown("---")
    st.markdown("### 🚀 Better Alternatives")

    if sector_filter == "All Sectors":
        candidates = scores[scores["Company"] != selected].copy()
    else:
        candidates = scores[
            (scores["Company"] != selected) & (scores["Sector"] == sector_filter)
        ].copy()

    better = candidates[candidates["_score"] > selected_score].head(5)
    worse  = candidates[candidates["_score"] <= selected_score].head(3)

    if better.empty:
        st.success(f"✅ **{selected}** is already among the top performers! No better alternative found in the selected scope.")
    else:
        for _, row in better.iterrows():
            diff = row["_score"] - selected_score
            growth_diff = row["Price Growth %"] - growth_val

            # Signal badge
            if row["Bullish %"] >= 50:
                badge_color, badge_text = "#14532d", "🟢 BULLISH"
            elif row["Bearish %"] >= 50:
                badge_color, badge_text = "#4c0519", "🔴 BEARISH"
            else:
                badge_color, badge_text = "#1e3a5f", "🔵 STABLE"

            st.markdown(f"""
            <div style="background:#161b22;border:1px solid #30363d;border-radius:12px;
                        padding:16px 20px;margin-bottom:12px;display:flex;
                        justify-content:space-between;align-items:center;">
              <div>
                <div style="font-size:1.1rem;font-weight:700;color:#e6edf3;">{row['Company']}
                  <span style="background:{badge_color};color:white;font-size:0.7rem;
                               padding:2px 8px;border-radius:10px;margin-left:8px;">{badge_text}</span>
                </div>
                <div style="color:#8b949e;font-size:0.85rem;margin-top:4px;">
                  {row['Sector']} &nbsp;•&nbsp; Bullish: {row['Bullish %']:.1f}%
                  &nbsp;•&nbsp; Growth: <span style="color:{'#3fb950' if row['Price Growth %']>=0 else '#f85149'}">
                  {row['Price Growth %']:+.2f}%</span>
                  &nbsp;•&nbsp; Sentiment: {row['Avg Sentiment']:.3f}
                </div>
              </div>
              <div style="text-align:right;">
                <div style="color:#3fb950;font-size:0.9rem;font-weight:700;">
                  +{diff*100:.1f} pts vs {selected}
                </div>
                <div style="color:#8b949e;font-size:0.8rem;">Score: {row['_score']:.3f}</div>
              </div>
            </div>
            """, unsafe_allow_html=True)

    # ── Leaderboard Chart ──────────────────────────────────────
    st.markdown("---")
    st.markdown("### 🏆 Full Company Leaderboard")

    scope = scores if sector_filter == "All Sectors" else scores[scores["Sector"] == sector_filter]
    scope = scope.copy()
    scope["color"] = scope["Company"].apply(
        lambda c: "#f59e0b" if c == selected else ("#3fb950" if scope.loc[scope["Company"]==c, "_score"].values[0] > selected_score else "#58a6ff")
    )

    fig_lb = go.Figure()
    fig_lb.add_trace(go.Bar(
        x=scope["Company"],
        y=scope["Bullish %"],
        marker_color=scope["color"].tolist(),
        name="Bullish %",
        hovertemplate="<b>%{x}</b><br>Bullish: %{y:.1f}%<extra></extra>"
    ))
    fig_lb.add_hline(
        y=selected_row["Bullish %"], line_dash="dot",
        line_color="#f59e0b",
        annotation_text=f"{selected} baseline",
        annotation_position="top right"
    )
    fig_lb.update_layout(
        height=340, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=0, r=0, t=20, b=60),
        xaxis=dict(tickangle=-45, color="#8b949e"),
        yaxis=dict(title="Bullish %", color="#8b949e"),
        showlegend=False
    )
    st.plotly_chart(fig_lb, width="stretch")

    # ── Scatter: Growth vs Sentiment ──────────────────────────
    st.markdown("### 📈 Growth vs Sentiment Map")
    fig_sc = px.scatter(
        scope,
        x="Avg Sentiment", y="Price Growth %",
        size="Bullish %", color="Sector",
        hover_name="Company",
        color_discrete_sequence=px.colors.qualitative.Set2,
        template="plotly_dark"
    )
    # Highlight selected company
    sel_data = scope[scope["Company"] == selected]
    fig_sc.add_trace(go.Scatter(
        x=sel_data["Avg Sentiment"], y=sel_data["Price Growth %"],
        mode="markers+text", text=[selected],
        textposition="top center",
        marker=dict(size=16, color="#f59e0b", symbol="star"),
        showlegend=False
    ))
    fig_sc.update_layout(
        height=380, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=0, r=0, t=10, b=0)
    )
    st.plotly_chart(fig_sc, width="stretch")
