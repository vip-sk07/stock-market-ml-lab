import streamlit as st

def apply_styles():
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700;800&display=swap');
    
    /* ── Global ── */
    :root {
        --bg-color: #0d1117;
        --card-bg: #161b22;
        --border-color: #30363d;
        --primary-blue: #58a6ff;
        --success-green: #3fb950;
        --error-red: #f85149;
    }

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
        background: var(--bg-color) !important;
        color: #e6edf3;
    }
    
    .stApp { background: var(--bg-color); }

    /* ── Sidebar ── */
    [data-testid="stSidebar"] {
        background: #0d1117;
        border-right: 1px solid var(--border-color);
    }

    /* ── Metric cards ── */
    [data-testid="stMetric"] {
        background: var(--card-bg);
        border: 1px solid var(--border-color);
        border-radius: 12px;
        padding: 15px 20px;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        box-shadow: 0 4px 6px rgba(0,0,0,0.2);
    }
    
    [data-testid="stMetric"]:hover {
        border-color: var(--primary-blue);
        transform: translateY(-2px);
        box-shadow: 0 0 15px rgba(88, 166, 255, 0.2);
    }

    [data-testid="stMetricLabel"] { color: #8b949e; font-size: 12px; letter-spacing: 0.05em; font-weight: 600; }
    [data-testid="stMetricValue"] { color: white; font-size: 28px; font-weight: 800; }
    
    /* ── Custom Glass Cards ── */
    .glass-card {
        background: var(--card-bg);
        border: 1px solid var(--border-color);
        border-radius: 12px;
        padding: 24px;
        margin-bottom: 20px;
        backdrop-filter: blur(10px);
    }

    /* ── Section Headers ── */
    .section-header {
        border-left: 4px solid var(--primary-blue);
        padding-left: 15px;
        font-size: 1.25rem;
        font-weight: 700;
        color: #f0f6fc;
        margin: 30px 0 15px 0;
        letter-spacing: -0.01em;
    }

    /* ── Buttons ── */
    .stButton > button {
        background: linear-gradient(135deg, #238636, #2ea043);
        color: white;
        border: none;
        border-radius: 6px;
        font-weight: 700;
        padding: 10px 24px;
        transition: all 0.2s;
        width: 100%;
    }
    
    .stButton > button:hover {
        opacity: 0.9;
        transform: scale(1.01);
        box-shadow: 0 0 20px rgba(46, 160, 67, 0.4);
    }

    /* ── Pulse Animation ── */
    .live-badge {
        display: inline-block;
        background: var(--success-green);
        color: white;
        font-size: 10px;
        padding: 2px 10px;
        border-radius: 20px;
        font-weight: 800;
        text-transform: uppercase;
        animation: pulse 2s infinite;
    }
    @keyframes pulse { 0%,100%{opacity:1} 50%{opacity:0.6} }

    /* ── Main Header ── */
    .main-header {
        font-size: 2.5rem;
        font-weight: 800;
        background: linear-gradient(90deg, #58a6ff, #bc8cff);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.5rem;
    }
    /* Monospace for all numbers */
    [data-testid="stMetricValue"],
    [data-testid="stMetricDelta"],
    .pred-value,
    .dataframe td { font-family: 'Courier New', Courier, monospace !important; }
    </style>
    """, unsafe_allow_html=True)

def metric_row(data: dict):
    cols = st.columns(len(data))
    for col, (label, value, delta, positive) in zip(cols, data.values()):
        color = "#3fb950" if positive else "#f85149"
        col.markdown(f"""
        <div style="background:#161b22;border:1px solid #30363d;border-radius:12px;padding:16px;text-align:center;transition:all 0.3s">
            <div style="color:#8b949e;font-size:12px;letter-spacing:.05em;font-weight:600;text-transform:uppercase">{label}</div>
            <div style="color:#e6edf3;font-size:26px;font-weight:800;margin:5px 0">{value}</div>
            <div style="color:{color};font-size:13px;font-weight:600">{delta}</div>
        </div>
        """, unsafe_allow_html=True)
