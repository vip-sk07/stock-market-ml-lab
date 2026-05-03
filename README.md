# Stock Market ML Lab — Professional Terminal

An advanced, high-density machine learning dashboard for stock market analytics, inspired by professional trading terminals.

## 🚀 Key Advancements

- **Professional Terminal UI**: Dark-themed, high-contrast interface with custom glassmorphism and real-time metric cards.
- **Modular Architecture**: Clean separation of concerns with `components/` and `utils/` for scalability.
- **Real-Time Prediction Engine**: Instantaneous forecast updates in the Scenario Simulator as you adjust market conditions (no button click required).
- **Dynamic Algorithm Laboratory**:
    - **Classification**: Select from 7+ algorithms with live hyperparameter tuning.
    - **Regression**: Full suite of linear and ensemble models with real-time R²/RMSE metrics.
    - **Comparison Mode**: Automated leaderboard benchmarking across multiple models.
- **Visual Analytics**: Professional-grade Candlestick charts with SMA overlays and interactive correlation heatmaps.

## 🛠️ Project Structure

```
.
├── app.py                  # Modular Entry Point
├── styles.py               # Global CSS & Custom UI Components
├── components/             # Page-level UI Modules
│   ├── data_explorer.py
│   ├── model_lab.py
│   ├── scenario_sim.py
│   ├── visual_analytics.py
│   └── system_info.py
├── utils/                  # Backend Logic
│   ├── preprocessing.py
│   └── state.py
├── models/                 # Serialized Artifacts
└── requirements.txt
```

## 📦 Setup & Execution

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Run Terminal**:
   ```bash
   streamlit run app.py
   ```

## 🎯 Syllabus Alignment

This laboratory covers core machine learning paradigms including:
- **Supervised Learning**: Logistic Regression, Decision Trees (CART), kNN, Naive Bayes.
- **Ensemble Methods**: Bagging, AdaBoost, Random Forest, Gradient Boosting.
- **Unsupervised Learning**: KMeans, DBSCAN, Hierarchical Clustering.
- **Evaluation**: ROC-AUC, Confusion Matrix, R², RMSE, Silhouette Scores.

---
*Developed for Academic Portfolio — Data Analysis Mini Project.*
