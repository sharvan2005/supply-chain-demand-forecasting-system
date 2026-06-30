"""
Warehouse ABC Inventory Classification
Author: Final Year BE CSE (IoT) Student
Course: Industrial Internship Mini-Project
Description: Classifies warehouse SKUs into A, B, and C categories based on their
             Annual Consumption Value (Annual Demand * Unit Price).
             Provides a summary report on value concentration.
"""

import os
import pandas as pd
import numpy as np

# Files
INVENTORY_FILE = "sample_inventory_data.csv"
OUTPUT_ABC_FILE = "abc_analysis_results.csv"

# ABC Thresholds (standard industry norms)
A_THRESHOLD = 0.80  # Top 80% of value
B_THRESHOLD = 0.95  # Next 15% of value (cumulative 95%)
# Class C constitutes the remaining 5%

def run_abc_analysis():
    if not os.path.exists(INVENTORY_FILE):
        print(f"Error: {INVENTORY_FILE} not found. Please run generate_data.py first.")
        return
        
    print(f"Loading SKU details from '{INVENTORY_FILE}'...")
    df = pd.read_csv(INVENTORY_FILE)
    
    # 1. Calculate Annual Demand & Annual Consumption Value
    df['annual_demand'] = df['avg_daily_demand'] * 365
    df['annual_consumption_value_inr'] = df['annual_demand'] * df['item_value_inr']
    
    # 2. Sort SKUs by Annual Consumption Value in descending order
    df_sorted = df.sort_values(by='annual_consumption_value_inr', ascending=False).reset_index(drop=True)
    
    # 3. Calculate cumulative metrics
    total_consumption_value = df_sorted['annual_consumption_value_inr'].sum()
    df_sorted['cumulative_value_inr'] = df_sorted['annual_consumption_value_inr'].cumsum()
    df_sorted['cumulative_value_percent'] = df_sorted['cumulative_value_inr'] / total_consumption_value
    
    # 4. Assign ABC Category
    def classify(row):
        if row['cumulative_value_percent'] <= A_THRESHOLD:
            return 'A'
        elif row['cumulative_value_percent'] <= B_THRESHOLD:
            return 'B'
        else:
            return 'C'
            
    df_sorted['abc_category'] = df_sorted.apply(classify, axis=1)
    
    # 5. Save results to CSV
    # Keep key columns for clean output
    cols_to_save = [
        'sku_id', 'sku_name', 'sku_category', 'item_value_inr', 
        'annual_demand', 'annual_consumption_value_inr', 
        'cumulative_value_percent', 'abc_category'
    ]
    df_sorted[cols_to_save].to_csv(OUTPUT_ABC_FILE, index=False)
    print(f"ABC Analysis completed successfully! Saved to '{OUTPUT_ABC_FILE}'.")
    
    # 6. Generate summary tables for the console report
    print("\n==================================================")
    print("           ABC ANALYSIS CONSOLIDATED REPORT")
    print("==================================================")
    
    summary = df_sorted.groupby('abc_category').agg(
        sku_count=('sku_id', 'count'),
        total_value=('annual_consumption_value_inr', 'sum')
    ).reset_index()
    
    total_skus = len(df_sorted)
    
    summary['sku_percentage'] = (summary['sku_count'] / total_skus) * 100
    summary['value_percentage'] = (summary['total_value'] / total_consumption_value) * 100
    
    # Format and display
    print(f"Total Warehouse SKUs:           {total_skus}")
    print(f"Total Annual Consumption Value: INR {total_consumption_value:,.2f}\n")
    
    print("ABC Class Breakdown:")
    for _, row in summary.iterrows():
        cat = row['abc_category']
        count = int(row['sku_count'])
        pct_skus = row['sku_percentage']
        val = row['total_value']
        pct_val = row['value_percentage']
        
        desc = ""
        if cat == 'A':
            desc = "High Value (Tight Control)"
        elif cat == 'B':
            desc = "Medium Value (Moderate Control)"
        elif cat == 'C':
            desc = "Low Value (Relaxed Control)"
            
        print(f" Class {cat} ({desc}):")
        print(f"   - SKU Count:   {count} ({pct_skus:.1f}% of total SKUs)")
        print(f"   - Annual Cost: INR {val:,.2f} ({pct_val:.1f}% of total value)")
        
    print("==================================================")
    
    # Display top 3 class A items
    print("\nTop 3 Value-Drivers (Class A items):")
    top_a = df_sorted[df_sorted['abc_category'] == 'A'].head(3)
    for _, row in top_a.iterrows():
        print(f" - {row['sku_id']} ({row['sku_name']}): Unit Value: INR {row['item_value_inr']:.2f}, Annual Cost: INR {row['annual_consumption_value_inr']:,.2f}")
    print("==================================================")

if __name__ == "__main__":
    run_abc_analysis()
