import hashlib
from typing import Dict

import pandas as pd
import streamlit as st

from .models import train_and_predict


def serialize_dataframe_for_ml(df: pd.DataFrame) -> str:
    return df.reset_index().to_json(date_format="iso", orient="split")


@st.cache_data(ttl=300, show_spinner=False)
def load_ml_predictions(symbol: str, df_serialized: str) -> Dict:
    """Train or infer ML models for the current symbol and dataset."""
    try:
        df_hash = hashlib.sha256(df_serialized.encode()).hexdigest()
        result = train_and_predict(df_hash, df_serialized, symbol)
        if not isinstance(result, dict):
            return {"error": "ML result generation failed"}
        return result
    except Exception as exc:
        return {"error": str(exc)}
