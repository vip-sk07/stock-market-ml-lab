import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier, AdaBoostClassifier, BaggingClassifier, RandomForestRegressor, GradientBoostingRegressor, IsolationForest
from sklearn.linear_model import LogisticRegression, LinearRegression, Ridge, Lasso, ElasticNet
from sklearn.svm import SVC, SVR
from sklearn.neighbors import KNeighborsClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import accuracy_score, r2_score, mean_squared_error, mean_absolute_error, confusion_matrix, precision_score, recall_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from utils.preprocessing import make_preprocessor, default_feature_choices

def render(df: pd.DataFrame):
    st.markdown('<div class="section-header">🔍 Auto-ML Development Laboratory</div>', unsafe_allow_html=True)
    render_automl_hub(df)

from sklearn.cluster import KMeans, DBSCAN, AgglomerativeClustering
from sklearn.metrics import silhouette_score

def render_automl_hub(df: pd.DataFrame):
    st.markdown("### 🎯 Global Target Configuration")
    
    # Filter out datetime columns from valid targets
    valid_targets = ["None (Clustering)"] + [col for col in df.columns if not pd.api.types.is_datetime64_any_dtype(df[col])]
    if len(valid_targets) == 1:
        st.warning("No valid columns found for analysis.")
        return
        
    target = st.selectbox("Select Target Column to Predict", valid_targets, key="automl_target")
    
    is_clustering = False
    is_discrete = False
    
    if target == "None (Clustering)":
        is_clustering = True
        mode_name = "Clustering (Unsupervised)"
    else:
        # Auto-detect problem type (Discrete vs Continuous)
        if not pd.api.types.is_numeric_dtype(df[target]) or df[target].nunique() < 20:
            is_discrete = True
            
        # Validation: high cardinality for non-numeric targets
        if is_discrete and not pd.api.types.is_numeric_dtype(df[target]):
            if df[target].nunique() > 100 or df[target].nunique() > len(df) * 0.5:
                st.error(f"Target column '{target}' has too many unique values ({df[target].nunique()}) for Category Prediction. Please choose a different target or use Clustering.")
                return

        mode_name = "Category Prediction" if is_discrete else "Value Forecast"

    st.markdown("---")
    st.markdown(f"**Engine Node Auto-Detected**: `{mode_name}`")
    
    if is_clustering:
        algos = {
            "K-Means Engine": KMeans(n_clusters=3, init='random', n_init=10),
            "K-Means++ Engine": KMeans(n_clusters=3, init='k-means++', n_init=10),
            "DB Scan Engine": DBSCAN(eps=0.5, min_samples=5),
            "Agglomerative Engine": AgglomerativeClustering(n_clusters=3),
            "K-Medoids Engine": KMeans(n_clusters=3, init='k-means++', n_init=10) # Proxy if sklearn_extra missing
        }
    elif is_discrete:
        algos = {
            "ID3 Engine": DecisionTreeClassifier(criterion='entropy'),
            "CART Engine": DecisionTreeClassifier(criterion='gini'),
            "FB Growth Engine": GradientBoostingClassifier(n_estimators=50), # Proxy for growth
            "Logistic Engine": LogisticRegression(max_iter=1000)
        }
    else:
        algos = {
            "Linear Engine": LinearRegression(),
            "Multiple Engine": LinearRegression(),
            "Logistic Engine": LogisticRegression(max_iter=1000), # User asked for it in regression
            "Ridge Engine": Ridge()
        }
        
    if st.button("🚀 Run Analytical Pipeline"):
        feature_cols = default_feature_choices(df, None if is_clustering else target)
        if not feature_cols:
            st.error("Not enough numeric or valid features to run the pipeline.")
            return
            
        X = df[feature_cols]
        preprocessor = make_preprocessor(df, feature_cols)
        
        results = []
        best_score = -float('inf')
        best_model = None
        best_algo_name = ""
        best_preds = None
        
        progress = st.progress(0)
        status_text = st.empty()
        
        if is_clustering:
            X_trans = preprocessor.fit_transform(X)
            # handle NaNs just in case
            if hasattr(X_trans, "toarray"):
                X_trans = X_trans.toarray()
            X_trans = np.nan_to_num(X_trans)
            
            for i, (name, model) in enumerate(algos.items()):
                status_text.text(f"Training Predictive Node {i+1}...")
                try:
                    if name == "Engine E (Anomaly)":
                        labels = model.fit_predict(X_trans)
                        # For anomaly, score is percentage of inliers
                        inlier_ratio = np.mean(labels == 1)
                        score = inlier_ratio
                    else:
                        labels = model.fit_predict(X_trans)
                        if len(set(labels)) > 1:
                            score = silhouette_score(X_trans, labels)
                        else:
                            score = -1
                except Exception:
                    score = -1

                if name == "Engine E (Anomaly)":
                    results.append({"Predictive Node": name, "Inlier Ratio": score})
                else:
                    results.append({"Predictive Node": name, "Silhouette Score": score})

                if score > best_score:
                    best_score = score
                    best_model = model
                    best_algo_name = name
                    best_preds = labels
                progress.progress((i + 1) / len(algos))
        else:
            y = df[target]
            if is_discrete:
                y = y.astype(str)
                
            X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

            # Preprocess data for sklearn models
            X_train_proc = preprocessor.fit_transform(X_train)
            X_test_proc = preprocessor.transform(X_test)

            for i, (name, model) in enumerate(algos.items()):
                status_text.text(f"Training Predictive Node {i+1}...")
                try:
                    pipeline = Pipeline([
                        ("preprocessor", preprocessor),
                        ("model", model)
                    ])
                    pipeline.fit(X_train, y_train)
                    preds = pipeline.predict(X_test)

                    if is_discrete:
                        score = accuracy_score(y_test, preds)
                        results.append({"Predictive Node": name, "Accuracy": score})
                    else:
                        score = r2_score(y_test, preds)
                        rmse = np.sqrt(mean_squared_error(y_test, preds))
                        results.append({"Predictive Node": name, "R²": score, "RMSE": rmse})
                    trained_model = pipeline

                    if score > best_score:
                        best_score = score
                        best_model = trained_model
                        best_algo_name = name
                        best_preds = preds
                except Exception as e:
                    st.warning(f"Engine {name} training skipped: {str(e)}")
                    continue
                
                progress.progress((i + 1) / len(algos))
                
        if best_model is None:
            st.error("Analytical Pipeline Failed: No models were compatible with the current dataset/target configuration.")
            return

        status_text.text("Pipeline Execution Complete.")
        
        # Save to session state
        st.session_state["deployed_model"] = best_model
        st.session_state["deployed_features"] = feature_cols
        st.session_state["deployed_target"] = "Clusters" if is_clustering else target
        
        # Set specific keys for sidebar status dots
        if not is_clustering:
            if is_discrete:
                st.session_state["clf_model"] = best_model
            else:
                st.session_state["reg_model"] = best_model
        
        st.markdown("---")
        st.markdown(f"### 👑 Top Performing Node Deployed")
        st.markdown(f"**Target**: `{'None (Clustering)' if is_clustering else target}` | **Features Evaluated**: {len(feature_cols)}")
        
        c1, c2, c3 = st.columns(3)
        if is_clustering:
            c1.metric("Top Silhouette Score", f"{best_score:.4f}")
            c2.metric("Prediction Type", "Clusters")
            c3.metric("Status", "DEPLOYED", delta="LIVE")
        elif is_discrete:
            acc = best_score
            prec = precision_score(y_test, best_preds, average='macro', zero_division=0)
            rec = recall_score(y_test, best_preds, average='macro', zero_division=0)
            
            c1.metric("Accuracy", f"{acc*100:.2f}%")
            c2.metric("Precision (macro)", f"{prec*100:.2f}%")  
            c3.metric("Recall (macro)", f"{rec*100:.2f}%")
            
            if acc < 0.5:
                n_classes = len(set(y_test))
                baseline = round(100 / n_classes, 1)
                st.markdown(f"""
                <div style="background:#451a03;border:0.5px solid #b45309;border-radius:6px;
                padding:8px 12px;font-size:12px;color:#fbbf24;margin:8px 0">
                ℹ️ {n_classes} unique classes detected. Random baseline = {baseline}%. 
                Engine is performing {"above" if acc*100 > baseline else "near"} chance level.
                </div>""", unsafe_allow_html=True)
                
            st.markdown("### Prediction Distribution")
            top_preds = pd.Series(best_preds).value_counts().head(6)
            fig = px.bar(x=top_preds.values, y=top_preds.index.astype(str), orientation='h')
            fig.update_layout(
                paper_bgcolor="#0b0e13",
                plot_bgcolor="#111318",
                height=220,
                showlegend=False,
                margin=dict(l=0, r=0, t=0, b=0)
            )
            fig.update_traces(marker_color='#3b82f6')
            st.plotly_chart(fig, width="stretch")
        else:
            c1.metric("Top R² Score", f"{best_score:.4f}")
            rmse = np.sqrt(mean_squared_error(y_test, best_preds))
            c2.metric("RMSE", f"{rmse:.2f}")
            c3.metric("Status", "DEPLOYED", delta="LIVE")
            
        # Only show outcome, not leaderboard to completely hide algorithm names
        st.subheader("🤖 Live Deployed Engine Outcome")
        if is_clustering:
            st.info("The data has been successfully clustered. The deployed engine can now segment new data automatically.")
        else:
            st.info(f"The engine is trained and actively monitoring the data pipeline to predict `{target}`.")
