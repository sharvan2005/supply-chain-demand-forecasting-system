"""
Supplier Performance Evaluation Module
Author: Final Year BE CSE (IoT) Student
Course: Industrial Internship Mini-Project
Description: Simulates 6-month historical procurement orders, models supplier lead time delays,
             fill rates, and quality scores, and computes key supplier reliability performance metrics.
"""

import os
import random
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

# Files
SUPPLIER_ORDERS_FILE = "sample_supplier_orders.csv"
OUTPUT_REPORT_FILE = "supplier_performance_summary.csv"

# Configure random seed
random.seed(42)
np.random.seed(42)

# Supplier Registry
SUPPLIERS = {
    "SUP001": {"name": "Apex Steel & Alloys", "base_lt": 7, "lt_std": 1.5, "target_fill": 0.98, "target_qual": 0.99},
    "SUP002": {"name": "Krishna Electronics & Chips", "base_lt": 15, "lt_std": 4.0, "target_fill": 0.92, "target_qual": 0.95}, # imported items, higher variance
    "SUP003": {"name": "Bharat Precision Castings", "base_lt": 10, "lt_std": 2.0, "target_fill": 0.95, "target_qual": 0.97},
    "SUP004": {"name": "Swastik Fasteners & Rubber", "base_lt": 4, "lt_std": 1.0, "target_fill": 0.99, "target_qual": 0.98}, # local, fast
    "SUP005": {"name": "Premier Power Systems", "base_lt": 12, "lt_std": 3.0, "target_fill": 0.96, "target_qual": 0.98}
}

def generate_supplier_orders(num_orders=150):
    """
    Generates a realistic historical log of POs placed over the last 6 months.
    """
    start_date = datetime(2026, 1, 1)
    orders = []
    
    # Load SKU master if available to assign real SKUs to orders
    if os.path.exists("sample_inventory_data.csv"):
        inventory_df = pd.read_csv("sample_inventory_data.csv")
        sku_pool = inventory_df.to_dict('records')
    else:
        sku_pool = []

    for i in range(1, num_orders + 1):
        order_id = f"PO_2026_{i:03d}"
        sup_id = random.choice(list(SUPPLIERS.keys()))
        sup_info = SUPPLIERS[sup_id]
        
        # Pick SKU and estimate quantity
        if sku_pool:
            sku = random.choice(sku_pool)
            sku_id = sku['sku_id']
            unit_price = sku['item_value_inr']
            # Ordered quantity based on daily demand scale
            order_qty = int(round(sku['avg_daily_demand'] * random.randint(7, 21)))
        else:
            sku_id = f"SKU_{random.randint(1, 100):03d}"
            unit_price = random.uniform(100, 5000)
            order_qty = random.randint(50, 500)
            
        ordered_date = start_date + timedelta(days=random.randint(0, 160))
        
        # Lead time modeling
        promised_lt = sup_info['base_lt']
        # Simulating actual lead time with possible delay
        actual_lt = int(round(np.random.normal(promised_lt, sup_info['lt_std'])))
        # Occasional supply chain disruption delay (10% chance)
        if random.random() < 0.10:
            actual_lt += random.randint(4, 12)
        actual_lt = max(1, actual_lt)  # minimum lead time of 1 day
        
        expected_delivery = ordered_date + timedelta(days=promised_lt)
        actual_delivery = ordered_date + timedelta(days=actual_lt)
        
        # Fill rate modeling: Delivered quantity vs ordered quantity
        fill_rate_chance = np.random.normal(sup_info['target_fill'], 0.03)
        fill_rate_chance = min(1.0, max(0.6, fill_rate_chance))  # Clamp between 60% and 100%
        qty_received = int(round(order_qty * fill_rate_chance))
        
        # Quality score modeling: Defects in the received batch
        qual_rate = np.random.normal(sup_info['target_qual'], 0.02)
        qual_rate = min(1.0, max(0.8, qual_rate))
        qty_accepted = int(round(qty_received * qual_rate))
        qty_defective = qty_received - qty_accepted
        
        total_order_value = order_qty * unit_price
        
        orders.append({
            "order_id": order_id,
            "supplier_id": sup_id,
            "supplier_name": sup_info['name'],
            "sku_id": sku_id,
            "ordered_qty": order_qty,
            "received_qty": qty_received,
            "defective_qty": qty_defective,
            "unit_price_inr": round(unit_price, 2),
            "order_value_inr": round(total_order_value, 2),
            "ordered_date": ordered_date.strftime("%Y-%m-%d"),
            "expected_delivery_date": expected_delivery.strftime("%Y-%m-%d"),
            "actual_delivery_date": actual_delivery.strftime("%Y-%m-%d"),
            "promised_lead_time_days": promised_lt,
            "actual_lead_time_days": actual_lt
        })
        
    df = pd.DataFrame(orders)
    df.to_csv(SUPPLIER_ORDERS_FILE, index=False)
    print(f"Generated {num_orders} historical orders and saved to '{SUPPLIER_ORDERS_FILE}'.")
    return df

def analyze_supplier_performance():
    if os.path.exists(SUPPLIER_ORDERS_FILE):
        df = pd.read_csv(SUPPLIER_ORDERS_FILE)
    else:
        df = generate_supplier_orders()
        
    # Convert date columns to datetime
    df['ordered_date'] = pd.to_datetime(df['ordered_date'])
    df['expected_delivery_date'] = pd.to_datetime(df['expected_delivery_date'])
    df['actual_delivery_date'] = pd.to_datetime(df['actual_delivery_date'])
    
    # 1. On-Time Delivery Rate (OTDR) calculation
    # On-time is defined as actual delivery date <= expected delivery date
    df['is_on_time'] = (df['actual_delivery_date'] <= df['expected_delivery_date']).astype(int)
    
    # 2. Delay calculation (days)
    df['delay_days'] = (df['actual_delivery_date'] - df['expected_delivery_date']).dt.days
    df['delay_days'] = df['delay_days'].apply(lambda x: max(0, x))
    
    # Aggregation per Supplier
    supplier_metrics = []
    
    for sup_id, info in SUPPLIERS.items():
        sup_df = df[df['supplier_id'] == sup_id]
        
        if sup_df.empty:
            continue
            
        total_orders = len(sup_df)
        on_time_orders = sup_df['is_on_time'].sum()
        otdr = (on_time_orders / total_orders) * 100
        
        avg_promised_lt = sup_df['promised_lead_time_days'].mean()
        avg_actual_lt = sup_df['actual_lead_time_days'].mean()
        avg_delay = sup_df['delay_days'].mean()
        
        total_ordered_qty = sup_df['ordered_qty'].sum()
        total_received_qty = sup_df['received_qty'].sum()
        fill_rate = (total_received_qty / total_ordered_qty) * 100
        
        total_defective = sup_df['defective_qty'].sum()
        quality_pass_rate = ((total_received_qty - total_defective) / total_received_qty * 100) if total_received_qty > 0 else 100
        
        # Supplier Reliability Index (Composite score)
        # Weightage: On-Time Rate (40%), Fill Rate (30%), Quality Pass Rate (30%)
        sri = (otdr * 0.40) + (fill_rate * 0.30) + (quality_pass_rate * 0.30)
        
        # Risk Categorization based on SRI
        if sri >= 95:
            risk_level = "Preferred (Low Risk)"
        elif sri >= 85:
            risk_level = "Approved (Medium Risk)"
        else:
            risk_level = "Under Review (High Risk)"
            
        supplier_metrics.append({
            "supplier_id": sup_id,
            "supplier_name": info['name'],
            "total_orders_placed": total_orders,
            "on_time_delivery_rate_percent": round(otdr, 2),
            "avg_lead_time_promised": round(avg_promised_lt, 1),
            "avg_lead_time_actual": round(avg_actual_lt, 1),
            "avg_delay_days": round(avg_delay, 1),
            "fill_rate_percent": round(fill_rate, 2),
            "quality_pass_rate_percent": round(quality_pass_rate, 2),
            "supplier_reliability_index": round(sri, 2),
            "status": risk_level
        })
        
    metrics_df = pd.DataFrame(supplier_metrics)
    metrics_df.to_csv(OUTPUT_REPORT_FILE, index=False)
    print(f"Performance report saved to '{OUTPUT_REPORT_FILE}'.")
    
    # Print Console Report
    print("\n==================================================")
    print("         SUPPLIER PERFORMANCE EVALUATION REPORT")
    print("==================================================")
    print(metrics_df[[
        'supplier_name', 'total_orders_placed', 'on_time_delivery_rate_percent', 
        'fill_rate_percent', 'quality_pass_rate_percent', 'supplier_reliability_index', 'status'
    ]].to_string(index=False))
    print("==================================================")
    
    # Highlight high-risk suppliers
    high_risk = metrics_df[metrics_df['supplier_reliability_index'] < 85]
    if not high_risk.empty:
        print("\nACTION REQUIRED: High Risk / Under-performing Suppliers:")
        for _, row in high_risk.iterrows():
            print(f" - {row['supplier_name']} ({row['supplier_id']}): SRI = {row['supplier_reliability_index']:.2f}% | Avg Delay = {row['avg_delay_days']} days | Status = {row['status']}")
    else:
        print("\nAll suppliers are currently operating within acceptable reliability thresholds.")
    print("==================================================")

if __name__ == "__main__":
    analyze_supplier_performance()
