# How It Works: Stock Market ML Lab Architecture

This document explains the internal mechanics of the **Stock Market ML Lab**, detailing how the application leverages the Streamlit framework to provide a real-time, reactive, and modular data analysis terminal.

## 1. The Streamlit Execution Model
Streamlit applications operate on a top-to-bottom execution model. Every time a user interacts with a widget (clicks a button, moves a slider, selects an option), the entire Python script (`app.py`) is rerun from top to bottom. 

To make the app efficient and maintain state across these reruns, we utilize two core Streamlit features:
* **Session State (`st.session_state`)**: Acts as a persistent dictionary across reruns to store data like loaded models, selected features, and active datasets.
* **Data Caching (`@st.cache_data`)**: Prevents expensive operations (like loading the dataset from disk or the internet) from running on every single user interaction.

---

## 2. Project Execution Flow

The application follows a strictly modular architecture to separate UI rendering from backend logic. 

### Step A: Entry Point (`app.py`)
When you run `streamlit run app.py`, the `main()` function serves as the central orchestrator:
1. **Configuration**: Initializes the page layout, title, and favicon.
2. **State & Styling**: Calls `init_state()` to set up empty variables in `st.session_state` and applies global CSS via `apply_styles()`.
3. **Data Loading**: Looks for an uploaded CSV in the sidebar. If none exists, it falls back to the default dataset (`dataset/Stock-Market-Dataset.csv`).
4. **Navigation**: Reads the selected tool from the sidebar radio buttons and conditionally executes the corresponding module inside the `components/` folder.

### Step B: Global State Management (`utils/state.py`)
Before any UI is rendered, `init_state()` guarantees that variables like `dataframe`, `deployed_model`, and `clf_model` exist. This prevents `KeyError` crashes when components try to read values that haven't been generated yet.

---

## 3. Component Breakdown (The Frontend)

Instead of one massive file, the UI is split into five distinct Python modules inside the `components/` directory. `app.py` simply passes the active `pandas.DataFrame` to the `render(df)` function of the selected component.

### 📊 1. Data Explorer (`data_explorer.py`)
* **Purpose**: Provides a top-level summary of the dataset.
* **Mechanics**: Uses Streamlit's `st.dataframe` and `st.metric` to show data types, null values, and summary statistics. It provides a comprehensive audit of data quality and feature distributions.

### 📉 2. Visual Analytics (`visual_analytics.py`)
* **Purpose**: High-density interactive charting.
* **Mechanics**: Uses the Plotly library (`go.Figure`) to render interactive candlestick charts, volume bars, and RSI oscillators. The charts react instantly to the "Timeframe" radio buttons because Streamlit reruns the file and recalculates the data bounds whenever the button is clicked.

### 🧪 3. Model Laboratory (`model_lab.py`)
* **Purpose**: The core Machine Learning engine.
* **Mechanics**: 
  1. The user selects a target variable.
  2. The app detects if the target is continuous (Regression) or categorical (Classification).
  3. Clicking "Run Analytical Pipeline" triggers a loop that trains multiple Scikit-Learn models concurrently using a `Pipeline` containing imputers and scalers.
  4. The model with the highest accuracy/R² score is selected as the "Best Model" and is saved to `st.session_state["deployed_model"]` so it survives the script rerun.

### 🔮 4. Scenario Simulator (`scenario_sim.py`)
* **Purpose**: "What-If" prediction interface using the model trained in the Model Lab.
* **Mechanics**: 
  1. It reads `st.session_state["deployed_model"]` and the required feature list.
  2. For every required feature, it generates an `st.slider` or `st.selectbox`.
  3. *Crucially*, because Streamlit reruns immediately on slider movement, the predictions update in real-time as the user drags the sliders—no "Submit" button required.

### ℹ️ 5. System Architecture (`system_info.py`)
* **Purpose**: A developer-focused audit trail.
* **Mechanics**: Audits the dataset structure (dtypes, features) and checks `st.session_state` to see if the regression or classification engines are currently active.

---

## 4. Backend Utilities (The Engine)

### Preprocessing (`utils/preprocessing.py`)
This file houses the heavy computational lifting to keep the UI files clean:
* `load_data()`: Wrapped in `@st.cache_data`. It loads the CSV into memory once and keeps it there.
* `calculate_indicators()`: Computes Simple Moving Averages (SMA) and the Relative Strength Index (RSI).
* `make_preprocessor()`: Dynamically builds a Scikit-Learn `ColumnTransformer` that imputes missing values and scales numeric columns based on the specific features selected for training.

---

## 5. UI/UX and CSS (`styles.py`)

Streamlit generates standard HTML. To achieve the "Professional Trading Terminal" glassmorphism aesthetic:
* `styles.py` injects raw CSS into the app using `st.markdown("<style>...</style>", unsafe_allow_html=True)`.
* It targets specific Streamlit HTML classes (like `[data-testid="stMetric"]`) to override the default white/gray styles with dark themes, custom gradients, and hover animations.
