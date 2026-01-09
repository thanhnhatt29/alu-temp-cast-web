import pandas as pd
import numpy as np
from config import Config

def load_data():
    """Reads CSV and parses dates."""
    print(f"Loading data from {Config.DATA_FILE}...")
    try:
        df = pd.read_csv(Config.DATA_FILE)
        df['START_DATE'] = pd.to_datetime(df['START_DATE'])
        return df
    except Exception as e:
        print(f"Error loading data: {e}")
        return pd.DataFrame()

# Global dataframe cache
_df_cache = load_data()

def get_filtered_data(start_date=None, end_date=None):
    global _df_cache
    if _df_cache.empty:
        _df_cache = load_data()
    
    df = _df_cache.copy()
    
    if start_date:
        df = df[df['START_DATE'] >= pd.to_datetime(start_date)]
    if end_date:
        df = df[df['START_DATE'] <= pd.to_datetime(end_date)]
        
    df = df.sort_values('START_DATE')
    
    # Filter Outliers (speed > 0, temperature > 0)
    df = df[(df['speed'] > 0) & (df['temperature'] > 0)]
    
    return df

def prepare_chart_data(df):
    # Select columns needed for chart
    chart_df = df[['START_DATE', 'speed', 'temperature', 'HEAT_ID', 'PROD_COUNTER']].fillna(0)
    chart_df['START_DATE'] = chart_df['START_DATE'].dt.strftime('%Y-%m-%d %H:%M:%S')
    
    # Filter for Scatter Plot (SAE1006AL)
    mask = df['STEEL_GRADE_NAME'].astype(str).str.upper().str.replace('-', '').str.contains('SAE1006AL')
    scatter_df = df[mask]
    
    scatter_data = scatter_df[['temperature', 'speed']].fillna(0).values.tolist()
    
    return {
        'dates': chart_df['START_DATE'].tolist(),
        'speed': chart_df['speed'].tolist(),
        'temperature': chart_df['temperature'].tolist(),
        'heat_id': chart_df['HEAT_ID'].tolist(),
        'prod_counter': chart_df['PROD_COUNTER'].tolist(),
        'scatter_data': scatter_data
    }
