# demand_forecasting.py
# Final Year BE CSE (IoT) Project - Rohan Deshmukh
# Compare Moving Average (3-Mo) vs Exponential Smoothing (alpha=0.3) for forecasting

import os
import pandas as pd
import numpy as np

DEMAND_DATA_FILE = "sample_demand_data.csv"
OUTPUT_FORECAST_FILE = "demand_forecast_summary.csv"

def moving_average_forecast(series, window=3):
    # Simple moving average forecast. Returns list of same length.
    forecasts = [np.nan] * len(series)
    for i in range(window, len(series)):
        # Forecast for period i is the average of previous 'window' periods
        forecasts[i] = np.mean(series[i-window:i])
    return forecasts

def exponential_smoothing_forecast(series, alpha=0.3):
    # Simple exponential smoothing forecast.
    forecasts = [np.nan] * len(series)
    if len(series) > 0:
        forecasts[0] = series[0] # Seed first forecast with first actual value
    for i in range(1, len(series)):
        forecasts[i] = alpha * series[i-1] + (1 - alpha) * forecasts[i-1]
    return forecasts

def calculate_mae(actuals, forecasts):
    # Compute Mean Absolute Error, ignoring any NaN values
    act_arr = np.array(actuals)
    fore_arr = np.array(forecasts)
    
    # Filter out NaNs where we don't have predictions or actuals
    valid = ~np.isnan(act_arr) & ~np.isnan(fore_arr)
    if not np.any(valid):
        return np.nan
        
    return np.mean(np.abs(act_arr[valid] - fore_arr[valid]))

def run_demand_forecasting():
    if not os.path.exists(DEMAND_DATA_FILE):
        print(f"Error: {DEMAND_DATA_FILE} not found. Run generate_data.py first.")
        return
        
    print(f"Loading monthly demand data from {DEMAND_DATA_FILE}...")
    df = pd.read_csv(DEMAND_DATA_FILE)
    
    # Ensure chronological order
    df = df.sort_values(by=['sku_id', 'date'])
    skus = df['sku_id'].unique()
    print(f"Loaded {len(skus)} unique SKUs. Run forecasting models...")
    
    results = []
    
    for sku in skus:
        try:
            sku_df = df[df['sku_id'] == sku]
            actuals = sku_df['demand_qty'].tolist()
            
            if len(actuals) < 6:
                # We need at least 6 months of historical data
                print(f"Warning: SKU {sku} has insufficient data. Skipping.")
                continue
                
            # Run models
            ma_preds = moving_average_forecast(actuals, window=3)
            es_preds = exponential_smoothing_forecast(actuals, alpha=0.3)
            
            # Compute MAE
            # MA(3) has NaNs in first 3 slots, so compare from index 3 onwards
            ma_mae = calculate_mae(actuals[3:], ma_preds[3:])
            # ES has NaN in index 0, so compare from index 1 onwards
            es_mae = calculate_mae(actuals[1:], es_preds[1:])
            
            # Predict for July 2026 (month 7)
            july_ma = np.mean(actuals[-3:])
            july_es = 0.3 * actuals[-1] + 0.7 * es_preds[-1]
            
            # Pick best forecast method based on MAE
            if pd.isna(ma_mae) and pd.isna(es_mae):
                best = "Naive (Last Value)"
                july_final = actuals[-1]
            elif pd.isna(ma_mae):
                best = "Exponential Smoothing"
                july_final = july_es
            elif pd.isna(es_mae):
                best = "Moving Average"
                july_final = july_ma
            else:
                if ma_mae < es_mae:
                    best = "Moving Average"
                    july_final = july_ma
                else:
                    best = "Exponential Smoothing"
                    july_final = july_es
                    
            results.append({
                'sku_id': sku,
                'sku_category': sku_df['sku_category'].iloc[0],
                'jan_actual': actuals[0],
                'feb_actual': actuals[1],
                'mar_actual': actuals[2],
                'apr_actual': actuals[3],
                'may_actual': actuals[4],
                'jun_actual': actuals[5],
                'ma_mae': round(ma_mae, 2) if not pd.isna(ma_mae) else np.nan,
                'es_mae': round(es_mae, 2) if not pd.isna(es_mae) else np.nan,
                'july_forecast_ma': round(july_ma, 1),
                'july_forecast_es': round(july_es, 1),
                'best_method': best,
                'july_recommended_forecast': round(july_final, 1)
            })
            
        except Exception as e:
            print(f"Error processing forecasting for SKU {sku}: {e}")
            continue

    if not results:
        print("No results generated.")
        return
        
    forecast_df = pd.DataFrame(results)
    forecast_df.to_csv(OUTPUT_FORECAST_FILE, index=False)
    print(f"Forecasts completed and saved to {OUTPUT_FORECAST_FILE}")
    
    # Calculate average errors for console output
    mean_ma_mae = forecast_df['ma_mae'].mean()
    mean_es_mae = forecast_df['es_mae'].mean()
    method_wins = forecast_df['best_method'].value_counts()
    
    print("\n" + "="*50)
    print("        DEMAND FORECASTING PERFORMANCE")
    print("="*50)
    print(f"Average MAE - Moving Average (3-Mo): {mean_ma_mae:.2f}")
    print(f"Average MAE - Exponential Smoothing: {mean_es_mae:.2f}")
    print("\nModel Selection Breakdown:")
    for method, count in method_wins.items():
        print(f" - {method}: {count} SKUs ({count/len(forecast_df)*100:.1f}%)")
        
    print("\nSample Forecasts (First 5 SKUs):")
    print(forecast_df[['sku_id', 'jun_actual', 'july_recommended_forecast', 'best_method']].head(5).to_string(index=False))
    print("="*50)

if __name__ == "__main__":
    run_demand_forecasting()
