import pandas as pd
import matplotlib.pyplot as plt
import os
import uuid
from typing import Dict, Any, Tuple

def load_and_clean_data(file_path: str) -> pd.DataFrame:
    """Loads CSV or Excel data and performs basic cleaning."""
    if file_path.endswith('.csv'):
        df = pd.read_csv(file_path)
    elif file_path.endswith('.xlsx'):
        df = pd.read_excel(file_path)
    else:
        raise ValueError("Unsupported file format. Must be .csv or .xlsx")
        
    # Basic cleaning
    # Drop rows where all elements are missing
    df = df.dropna(how='all')
    # Fill numeric NaNs with mean, categorical with mode
    for col in df.columns:
        if pd.api.types.is_numeric_dtype(df[col]):
            df[col] = df[col].fillna(df[col].mean())
        else:
            df[col] = df[col].fillna(df[col].mode()[0] if not df[col].mode().empty else "Unknown")
            
    return df

def generate_summary_stats(df: pd.DataFrame) -> Dict[str, Any]:
    """Generates numeric summary statistics for LLM ingestion."""
    numeric_df = df.select_dtypes(include='number')
    if numeric_df.empty:
        return {"error": "No numeric columns found for KPI calculation."}
        
    summary = numeric_df.describe().to_dict()
    
    # Calculate simple correlation matrix
    corr = numeric_df.corr().to_dict()
    
    return {
        "columns": list(df.columns),
        "row_count": len(df),
        "statistics": summary,
        "correlations": corr
    }

def generate_charts(df: pd.DataFrame) -> list[str]:
    """Generates basic trend and correlation charts based on numeric data."""
    chart_paths = []
    numeric_df = df.select_dtypes(include='number')
    
    if numeric_df.empty:
        return chart_paths
        
    outputs_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "outputs"))
    os.makedirs(outputs_dir, exist_ok=True)
    
    # Generate a trend line for the first two numeric columns
    if len(numeric_df.columns) >= 2:
        col1, col2 = numeric_df.columns[0], numeric_df.columns[1]
        
        plt.figure(figsize=(10, 6))
        plt.scatter(numeric_df[col1], numeric_df[col2], alpha=0.5)
        plt.title(f"Relationship: {col1} vs {col2}")
        plt.xlabel(col1)
        plt.ylabel(col2)
        plt.grid(True)
        
        path1 = os.path.join(outputs_dir, f"chart_{uuid.uuid4().hex[:6]}.png")
        plt.savefig(path1)
        plt.close()
        chart_paths.append(path1)
        
    # Generate a distribution (histogram) for the first numeric column
    if len(numeric_df.columns) >= 1:
        col1 = numeric_df.columns[0]
        
        plt.figure(figsize=(10, 6))
        plt.hist(numeric_df[col1], bins=20, color='skyblue', edgecolor='black')
        plt.title(f"Distribution of {col1}")
        plt.xlabel(col1)
        plt.ylabel("Frequency")
        
        path2 = os.path.join(outputs_dir, f"chart_{uuid.uuid4().hex[:6]}.png")
        plt.savefig(path2)
        plt.close()
        chart_paths.append(path2)
        
    return chart_paths
