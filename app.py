from flask import Flask, render_template, jsonify, request
import pandas as pd
import os
import numpy as np
from sklearn.linear_model import LinearRegression

app = Flask(__name__)

# Data file path
DATA_FILE = r'e:\OneDrive - hoaphat.com.vn\Code\ai-loss\01-data\TSC_clean.csv'

def load_data():
    """Reads CSV and parses dates once (cached in memory if needed, but here re-read for simplicity or minimal cache)."""
    # For a 150MB file, reading every request is slow. 
    # Better to read once at startup or cache. 
    # Let's read once at module level for prototype.
    print(f"Loading data from {DATA_FILE}...")
    try:
        df = pd.read_csv(DATA_FILE)
        df['START_DATE'] = pd.to_datetime(df['START_DATE'])
        return df
    except Exception as e:
        print(f"Error loading data: {e}")
        return pd.DataFrame()

# Global dataframe (simple caching)
df = load_data()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/data')
def get_data():
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    
    filtered_df = df.copy()
    
    if start_date:
        filtered_df = filtered_df[filtered_df['START_DATE'] >= pd.to_datetime(start_date)]
    if end_date:
        filtered_df = filtered_df[filtered_df['START_DATE'] <= pd.to_datetime(end_date)]
    
    # Sort just in case
    filtered_df = filtered_df.sort_values('START_DATE')
    
    # Filter Outliers (User request: remove speed=0, temperature=0)
    # Using strict > 0 check to remove valid but non-operational states (e.g. stopped casting)
    filtered_df = filtered_df[(filtered_df['speed'] > 0) & (filtered_df['temperature'] > 0)]
    
    # Select columns needed for chart to reduce payload
    # Speed, Temperature, Date, Metadata
    # Handling NaNs for JSON serialization
    chart_data = filtered_df[['START_DATE', 'speed', 'temperature', 'HEAT_ID', 'PROD_COUNTER']].fillna(0)
    
    chart_data['START_DATE'] = chart_data['START_DATE'].dt.strftime('%Y-%m-%d %H:%M:%S')
    
    # Filter for Scatter Plot (Roughly SAE1006AL)
    # User request: "chỉ cần có sae1006al là được"
    # Logic: Remove dashes, convert to upper, check if contains 'SAE1006AL'
    
    # Debug: Check unique grades in filtered set
    # print(f"Unique grades in range: {filtered_df['STEEL_GRADE_NAME'].unique()}")
    
    mask = filtered_df['STEEL_GRADE_NAME'].astype(str).str.upper().str.replace('-', '').str.contains('SAE1006AL')
    scatter_df = filtered_df[mask]
    
    print(f"Found {len(scatter_df)} rows for SAE1006AL variants in selected range.")
    
    # Prepare scatter data for JSON
    scatter_data = scatter_df[['temperature', 'speed']].fillna(0).values.tolist()

    return jsonify({
        'dates': chart_data['START_DATE'].tolist(),
        'speed': chart_data['speed'].tolist(),
        'temperature': chart_data['temperature'].tolist(),
        'heat_id': chart_data['HEAT_ID'].tolist(),
        'prod_counter': chart_data['PROD_COUNTER'].tolist(),
        'scatter_data': scatter_data
    })

if __name__ == '__main__':
    app.run(debug=True)
