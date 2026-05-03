import pandas as pd
import numpy as np
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
import streamlit as st

@st.cache_data
def load_data(file_source: str):
    df = pd.read_csv(file_source)
    if "Date" in df.columns:
        parsed = pd.to_datetime(df["Date"], errors="coerce", dayfirst=True)
        if parsed.notna().any():
            df["Date"] = parsed
    return df

def calculate_indicators(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    if "Close_price" in df.columns:
        df["SMA_20"] = df["Close_price"].rolling(window=20).mean()
        df["SMA_50"] = df["Close_price"].rolling(window=50).mean()
        
        delta = df["Close_price"].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
        rs = gain / loss.replace(0, np.finfo(float).eps)
        df["RSI"] = 100 - (100 / (1 + rs))
        
        df["Rolling_Volatility"] = df["Close_price"].rolling(window=20).std()
        
    if "Close_price" in df.columns and "Open_price" in df.columns:
        df["Price_Direction"] = np.where(df["Close_price"] > df["Open_price"], "Up", "Down")
        
    return df

def split_feature_types(df: pd.DataFrame, feature_cols: list[str]):
    numeric_cols = [col for col in feature_cols if pd.api.types.is_numeric_dtype(df[col]) and not pd.api.types.is_datetime64_any_dtype(df[col])]
    categorical_cols = [col for col in feature_cols if col not in numeric_cols and not pd.api.types.is_datetime64_any_dtype(df[col])]
    return numeric_cols, categorical_cols

def make_preprocessor(df: pd.DataFrame, feature_cols: list[str]):
    numeric_cols, categorical_cols = split_feature_types(df, feature_cols)
    return ColumnTransformer(
        transformers=[
            (
                "num",
                Pipeline(
                    steps=[
                        ("imputer", SimpleImputer(strategy="median")),
                        ("scaler", StandardScaler()),
                    ]
                ),
                numeric_cols,
            ),
            (
                "cat",
                Pipeline(
                    steps=[
                        ("imputer", SimpleImputer(strategy="most_frequent")),
                        ("onehot", OneHotEncoder(handle_unknown="ignore")),
                    ]
                ),
                categorical_cols,
            ),
        ]
    )
def generate_automated_features(df: pd.DataFrame, entity_id: str = "index") -> pd.DataFrame:
    """Generate automated features using Featuretools"""
    try:
        import featuretools as ft
    except ImportError:
        raise ImportError(
            "featuretools is not installed. Run: pip install featuretools"
        )
    # Create an entityset
    es = ft.EntitySet(id="stock_data")

    # Add entity
    df_copy = df.reset_index().rename(columns={"index": entity_id})
    es = es.add_entity("stocks", df_copy, entity_id)

    # Run deep feature synthesis
    features, feature_defs = ft.dfs(entityset=es, target_entity="stocks", max_depth=2, verbose=False)

    # Remove original columns to avoid duplication
    new_features = features.drop(columns=[col for col in df.columns if col in features.columns])

    # Merge back
    result = pd.concat([df, new_features], axis=1)

    return result

def default_feature_choices(df: pd.DataFrame, target: str | None = None) -> list[str]:
    preferred = [
        "Open_price",
        "High_price",
        "Low_price",
        "Trading_volume",
        "Market_cap",
        "PE_Ratio",
        "Dividend_Yield",
        "Volatility",
        "Sentiment_Score",
    ]
    valid_cols = [col for col in df.columns if not pd.api.types.is_datetime64_any_dtype(df[col])]
    choices = [col for col in preferred if col in valid_cols and col != target]
    if not choices:
        choices = [col for col in valid_cols if col != target][:5]
    return choices
