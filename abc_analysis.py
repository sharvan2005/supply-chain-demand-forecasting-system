# abc_analysis.py
# Final Year BE CSE (IoT) Project - Rohan Deshmukh
# ABC Inventory Classification based on Annual Consumption Value

import os
import pandas as pd

# Load files
INVENTORY_FILE = "sample_inventory_data.csv"
OUTPUT_ABC_FILE = "abc_analysis_results.csv"

def run_abc_analysis():
    if not os.path.exists(INVENTORY_FILE):
        print(f"Error: {INVENTORY_FILE} not found. Run generate_data.py first.")
        return
        
    print(f"Loading SKU details from {INVENTORY_FILE}...")
    df = pd.read_csv(INVENTORY_FILE)
    
    # 1. Calculate Annual Consumption Value (Annual Demand * Price per unit)
    # Note: Annual demand = average daily demand * 365 days
    df['annual_demand'] = df['avg_daily_demand'] * 365
    df['annual_consumption_value'] = df['annual_demand'] * df['item_value_inr']
    
    # 2. Sort by consumption value descending
    df_sorted = df.sort_values(by='annual_consumption_value', ascending=False).reset_index(drop=True)
    
    # 3. Cumulative calculations
    total_value = df_sorted['annual_consumption_value'].sum()
    df_sorted['cumulative_value'] = df_sorted['annual_consumption_value'].cumsum()
    df_sorted['cumulative_percentage'] = df_sorted['cumulative_value'] / total_value
    
    # 4. Assign ABC Categories
    # A: Top 80% value, B: next 15% (cumulative 95%), C: rest 5%
    categories = []
    for pct in df_sorted['cumulative_percentage']:
        if pct <= 0.80:
            categories.append('A')
        elif pct <= 0.95:
            categories.append('B')
        else:
            categories.append('C')
            
    df_sorted['abc_category'] = categories
    
    # Save the output CSV
    cols_to_save = [
        'sku_id', 'sku_name', 'sku_category', 'item_value_inr', 
        'annual_demand', 'annual_consumption_value', 
        'cumulative_percentage', 'abc_category'
    ]
    df_sorted[cols_to_save].to_csv(OUTPUT_ABC_FILE, index=False)
    print(f"ABC Analysis saved to {OUTPUT_ABC_FILE}")
    
    # Print a summary for the project report
    print("\n" + "="*50)
    print("           ABC ANALYSIS SUMMARY REPORT")
    print("="*50)
    
    # Count SKUs and total value per class
    summary_data = []
    for cat in ['A', 'B', 'C']:
        subset = df_sorted[df_sorted['abc_category'] == cat]
        count = len(subset)
        val_sum = subset['annual_consumption_value'].sum()
        summary_data.append({
            'Class': cat,
            'SKUs': count,
            'SKU_%': (count / len(df_sorted)) * 100,
            'Value_INR': val_sum,
            'Value_%': (val_sum / total_value) * 100
        })
        
    summary_df = pd.DataFrame(summary_data)
    print(f"Total SKUs: {len(df_sorted)}")
    print(f"Total Annual Value: INR {total_value:,.2f}\n")
    print(summary_df.to_string(index=False))
    print("="*50)

if __name__ == "__main__":
    run_abc_analysis()
