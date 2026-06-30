"""
Warehouse Demand Forecasting Module
Author: Final Year BE CSE (IoT) Student
Course: Industrial Internship Mini-Project
Description: Reads historical 6-month demand data, aggregates monthly figures,
             implements Moving Average (MA) and Exponential Smoothing (ES) models,
             compares accuracy (MAE), and forecasts July 2026 demand.
             Includes robust validation check blocks to prevent crashes on missing/corrupt data.
"""

import os
import pandas as pd
import numpy as np

# Files
DEMAND_DATA_FILE = "sample_demand_data.csv"
OUTPUT_FORECAST_FILE = "demand_forecast_summary.csv"

def moving_average_forecast(series, window=3):
    """
    Computes moving average.
    For a given index t, the forecast is the average of elements [t-window, ..., t-1]
    """
    if len(series) < window:
        return [np.nan] * len(series)
    forecasts = [np.nan] * len(series)
    for i in range(window, len(series)):
        forecasts[i] = np.mean(series[i-window:i])
    return forecasts

def exponential_smoothing_forecast(series, alpha=0.3):
    """
    Computes single exponential smoothing.
    F_t = alpha * A_{t-1} + (1 - alpha) * F_{t-1}
    F_1 = A_0 (Initial forecast equals first actual)
    """
    forecasts = [np.nan] * len(series)
    if len(series) > 0:
        forecasts[0] = series[0]  # First forecast is first actual
    for i in range(1, len(series)):
        forecasts[i] = alpha * series[i-1] + (1 - alpha) * forecasts[i-1]
    return forecasts

def calculate_mae(actuals, forecasts):
    """
    Mean Absolute Error calculation, ignoring NaNs.
    """
    actuals = np.array(actuals)
    forecasts = np.array(forecasts)
    
    # Filter out indexes where forecast or actual is NaN/Null
    mask = ~np.isnan(actuals) & ~np.isnan(forecasts)
    if not np.any(mask):
        return np.nan
        
    return np.mean(np.abs(actuals[mask] - forecasts[mask]))

def run_demand_forecasting():
    if not os.path.exists(DEMAND_DATA_FILE):
        print(f"Error: {DEMAND_DATA_FILE} not found. Please run generate_data.py first.")
        return
        
    print(f"Loading monthly demand data from '{DEMAND_DATA_FILE}'...")
    try:
        df = pd.read_csv(DEMAND_DATA_FILE)
    except Exception as e:
        print(f"Error reading file {DEMAND_DATA_FILE}: {e}")
        return

    # Check for empty dataframe
    if df.empty:
        print("Error: Demand data file is empty.")
        return

    # Validate required columns
    required_cols = ['sku_id', 'date', 'demand_qty', 'sku_category']
    for col in required_cols:
        if col not in df.columns:
            print(f"Error: Missing required column '{col}' in demand dataset.")
            return

    # Sort data to ensure chronological ordering
    df = df.sort_values(by=['sku_id', 'date'])
    
    # Retrieve unique SKUs
    skus = df['sku_id'].unique()
    print(f"Found {len(skus)} unique SKUs in the dataset. Calculating forecasts...")
    
    forecast_results = []
    
    for sku in skus:
        try:
            sku_data = df[df['sku_id'] == sku].copy()
            
            # Get actual demand list (should be 6 months: Jan, Feb, Mar, Apr, May, Jun)
            actuals = sku_data['demand_qty'].tolist()
            
            if len(actuals) < 6:
                # Print warning but don't crash, skip this SKU
                print(f"Warning: SKU {sku} has only {len(actuals)} historical records. Skipping forecasting.")
                continue
                
            # Compute Moving Average (Window = 3)
            ma_forecast = moving_average_forecast(actuals, window=3)
            
            # Compute Exponential Smoothing (Alpha = 0.3)
            es_forecast = exponential_smoothing_forecast(actuals, alpha=0.3)
            
            # Calculate MAE for model performance evaluation
            # MA is only valid from index 3 onwards (months 4, 5, 6)
            ma_mae = calculate_mae(actuals[3:], ma_forecast[3:])
            # ES is valid from index 1 onwards (months 2, 3, 4, 5, 6)
            es_mae = calculate_mae(actuals[1:], es_forecast[1:])
            
            # Generate July 2026 Forecast (Month 7)
            july_ma = np.mean(actuals[-3:])
            july_es = 0.3 * actuals[-1] + 0.7 * es_forecast[-1]
            
            # Determine best method based on lowest MAE
            if pd.isna(ma_mae) and pd.isna(es_mae):
                best_method = "None"
                recommended_july_forecast = actuals[-1]  # Default to last value (naive)
            elif pd.isna(ma_mae):
                best_method = "Exponential Smoothing"
                recommended_july_forecast = july_es
            elif pd.isna(es_mae):
                best_method = "Moving Average"
                recommended_july_forecast = july_ma
            else:
                if ma_mae < es_mae:
                    best_method = "Moving Average (3-Mo)"
                    recommended_july_forecast = july_ma
                else:
                    best_method = "Exponential Smoothing (a=0.3)"
                    recommended_july_forecast = july_es
                    
            forecast_results.append({
                'sku_id': sku,
                'sku_category': sku_data['sku_category'].iloc[0],
                'jan_demand': actuals[0],
                'feb_demand': actuals[1],
                'mar_demand': actuals[2],
                'apr_demand': actuals[3],
                'may_demand': actuals[4],
                'jun_demand': actuals[5],
                'ma_mae': round(ma_mae, 2) if not pd.isna(ma_mae) else np.nan,
                'es_mae': round(es_mae, 2) if not pd.isna(es_mae) else np.nan,
                'july_forecast_ma': round(july_ma, 1),
                'july_forecast_es': round(july_es, 1),
                'recommended_forecast_method': best_method,
                'july_final_forecast': round(recommended_july_forecast, 1)
            })
        except Exception as e:
            print(f"Error processing SKU {sku}: {e}")
            continue

    if not forecast_results:
        print("No forecasting results generated.")
        return

    forecast_df = pd.DataFrame(forecast_results)
    try:
        forecast_df.to_csv(OUTPUT_FORECAST_FILE, index=False)
        print(f"Demand forecasting complete! Summary saved to '{OUTPUT_FORECAST_FILE}'.")
    except Exception as e:
        print(f"Error saving output to {OUTPUT_FORECAST_FILE}: {e}")
        return
    
    # Calculate Overall Accuracy KPIs
    avg_ma_mae = forecast_df['ma_mae'].mean()
    avg_es_mae = forecast_df['es_mae'].mean()
    
    # Check which method is chosen most often
    method_counts = forecast_df['recommended_forecast_method'].value_counts()
    
    print("\n==================================================")
    print("        DEMAND FORECASTING MODEL PERFORMANCE")
    print("==================================================")
    print(f"Average MAE - Moving Average (3-Mo): {avg_ma_mae:.2f} units" if not pd.isna(avg_ma_mae) else "Average MAE - Moving Average: N/A")
    print(f"Average MAE - Exponential Smoothing: {avg_es_mae:.2f} units" if not pd.isna(avg_es_mae) else "Average MAE - Exponential Smoothing: N/A")
    print("\nBest Model Selection Breakdown:")
    for method, count in method_counts.items():
        pct = (count / len(forecast_df)) * 100
        print(f" - {method}: {count} SKUs ({pct:.1f}%)")
    
    # Display top 5 sample forecasts
    print("\nSample Forecasts (First 5 SKUs):")
    cols_to_print = ['sku_id', 'sku_category', 'jun_demand', 'july_final_forecast', 'recommended_forecast_method']
    print(forecast_df[cols_to_print].head(5).to_string(index=False))
    print("==================================================")

if __name__ == "__main__":
    run_demand_forecasting()
