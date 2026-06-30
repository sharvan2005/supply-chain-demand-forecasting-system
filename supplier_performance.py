# supplier_performance.py
# Final Year BE CSE (IoT) Project - Rohan Deshmukh
# Simulates 6-month historical PO records and calculates Supplier Reliability Index (SRI)

import os
import random
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

# Files
SUPPLIER_ORDERS_FILE = "sample_supplier_orders.csv"
OUTPUT_REPORT_FILE = "supplier_performance_summary.csv"

# Set seeds for consistent simulation run
random.seed(42)
np.random.seed(42)

# Supplier catalog with simulated performance parameters
SUPPLIERS = {
    "SUP001": {"name": "Apex Steel & Alloys", "base_lt": 7, "lt_std": 1.5, "target_fill": 0.98, "target_qual": 0.99},
    "SUP002": {"name": "Krishna Electronics & Chips", "base_lt": 15, "lt_std": 4.0, "target_fill": 0.92, "target_qual": 0.95}, # imported parts
    "SUP003": {"name": "Bharat Precision Castings", "base_lt": 10, "lt_std": 2.0, "target_fill": 0.95, "target_qual": 0.97},
    "SUP004": {"name": "Swastik Fasteners & Rubber", "base_lt": 4, "lt_std": 1.0, "target_fill": 0.99, "target_qual": 0.98}, # local vendor
    "SUP005": {"name": "Premier Power Systems", "base_lt": 12, "lt_std": 3.0, "target_fill": 0.96, "target_qual": 0.98}
}

def generate_supplier_orders(num_orders=150):
    start_date = datetime(2026, 1, 1)
    orders = []
    
    # Try to load real SKUs to link them to POs
    if os.path.exists("sample_inventory_data.csv"):
        inventory_df = pd.read_csv("sample_inventory_data.csv")
        sku_pool = inventory_df.to_dict('records')
    else:
        sku_pool = []

    for i in range(1, num_orders + 1):
        order_id = f"PO_2026_{i:03d}"
        sup_id = random.choice(list(SUPPLIERS.keys()))
        sup_info = SUPPLIERS[sup_id]
        
        if sku_pool:
            sku = random.choice(sku_pool)
            sku_id = sku['sku_id']
            unit_price = sku['item_value_inr']
            # Order qty based on average daily demand (around 1-3 weeks supply)
            order_qty = int(round(sku['avg_daily_demand'] * random.randint(7, 21)))
        else:
            sku_id = f"SKU_{random.randint(1, 100):03d}"
            unit_price = random.uniform(100, 5000)
            order_qty = random.randint(50, 500)
            
        ordered_date = start_date + timedelta(days=random.randint(0, 160))
        
        # Promised vs Actual lead times
        promised_lt = sup_info['base_lt']
        # actual lead time modeled as Gaussian with some noise
        actual_lt = int(round(np.random.normal(promised_lt, sup_info['lt_std'])))
        
        # Add 10% chance of shipment delays (customs/transit issues)
        if random.random() < 0.10:
            actual_lt += random.randint(4, 12)
        actual_lt = max(1, actual_lt)
        
        expected_delivery = ordered_date + timedelta(days=promised_lt)
        actual_delivery = ordered_date + timedelta(days=actual_lt)
        
        # Simulating delivery quantity (fill rate)
        fill_rate_chance = np.random.normal(sup_info['target_fill'], 0.03)
        fill_rate_chance = min(1.0, max(0.6, fill_rate_chance))
        qty_received = int(round(order_qty * fill_rate_chance))
        
        # Simulating quality inspections (accepted vs defective)
        qual_rate = np.random.normal(sup_info['target_qual'], 0.02)
        qual_rate = min(1.0, max(0.8, qual_rate))
        qty_accepted = int(round(qty_received * qual_rate))
        qty_defective = qty_received - qty_accepted
        
        orders.append({
            "order_id": order_id,
            "supplier_id": sup_id,
            "supplier_name": sup_info['name'],
            "sku_id": sku_id,
            "ordered_qty": order_qty,
            "received_qty": qty_received,
            "defective_qty": qty_defective,
            "unit_price_inr": round(unit_price, 2),
            "order_value_inr": round(order_qty * unit_price, 2),
            "ordered_date": ordered_date.strftime("%Y-%m-%d"),
            "expected_delivery_date": expected_delivery.strftime("%Y-%m-%d"),
            "actual_delivery_date": actual_delivery.strftime("%Y-%m-%d"),
            "promised_lead_time_days": promised_lt,
            "actual_lead_time_days": actual_lt
        })
        
    df = pd.DataFrame(orders)
    df.to_csv(SUPPLIER_ORDERS_FILE, index=False)
    print(f"Generated {num_orders} simulated POs and saved to {SUPPLIER_ORDERS_FILE}")
    return df

def analyze_supplier_performance():
    if os.path.exists(SUPPLIER_ORDERS_FILE):
        df = pd.read_csv(SUPPLIER_ORDERS_FILE)
    else:
        df = generate_supplier_orders()
        
    # Date conversion
    df['ordered_date'] = pd.to_datetime(df['ordered_date'])
    df['expected_delivery_date'] = pd.to_datetime(df['expected_delivery_date'])
    df['actual_delivery_date'] = pd.to_datetime(df['actual_delivery_date'])
    
    # 1. On-Time Delivery check
    df['is_on_time'] = (df['actual_delivery_date'] <= df['expected_delivery_date']).astype(int)
    
    # 2. Daily delay (days)
    df['delay_days'] = (df['actual_delivery_date'] - df['expected_delivery_date']).dt.days
    df['delay_days'] = df['delay_days'].apply(lambda x: max(0, x))
    
    supplier_metrics = []
    
    for sup_id, info in SUPPLIERS.items():
        sup_df = df[df['supplier_id'] == sup_id]
        
        if sup_df.empty:
            continue
            
        total_orders = len(sup_df)
        on_time_orders = sup_df['is_on_time'].sum()
        otdr = (on_time_orders / total_orders) * 100
        
        avg_promised = sup_df['promised_lead_time_days'].mean()
        avg_actual = sup_df['actual_lead_time_days'].mean()
        avg_delay = sup_df['delay_days'].mean()
        
        total_ordered = sup_df['ordered_qty'].sum()
        total_received = sup_df['received_qty'].sum()
        fill_rate = (total_received / total_ordered) * 100
        
        total_defective = sup_df['defective_qty'].sum()
        quality_pass_rate = ((total_received - total_defective) / total_received * 100) if total_received > 0 else 100
        
        # Composite score: On-Time (40%), Fill (30%), Quality (30%)
        sri = (otdr * 0.40) + (fill_rate * 0.30) + (quality_pass_rate * 0.30)
        
        # Status rating
        if sri >= 95:
            status = "Preferred (Low Risk)"
        elif sri >= 85:
            status = "Approved (Medium Risk)"
        else:
            status = "Under Review (High Risk)"
            
        supplier_metrics.append({
            "supplier_id": sup_id,
            "supplier_name": info['name'],
            "total_orders": total_orders,
            "on_time_rate_%": round(otdr, 1),
            "avg_promised_lt": round(avg_promised, 1),
            "avg_actual_lt": round(avg_actual, 1),
            "avg_delay_days": round(avg_delay, 1),
            "fill_rate_%": round(fill_rate, 1),
            "quality_pass_%": round(quality_pass_rate, 1),
            "sri_score": round(sri, 2),
            "status": status
        })
        
    metrics_df = pd.DataFrame(supplier_metrics)
    metrics_df.to_csv(OUTPUT_REPORT_FILE, index=False)
    print(f"Supplier Performance Summary saved to {OUTPUT_REPORT_FILE}")
    
    # Print console report
    print("\n" + "="*50)
    print("         SUPPLIER PERFORMANCE CONSOLIDATED REPORT")
    print("="*50)
    print(metrics_df[['supplier_name', 'total_orders', 'on_time_rate_%', 'fill_rate_%', 'sri_score', 'status']].to_string(index=False))
    print("="*50)

if __name__ == "__main__":
    analyze_supplier_performance()
