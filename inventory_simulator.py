"""
Warehouse Inventory Simulator
Author: Final Year BE CSE (IoT) Student
Course: Industrial Internship Mini-Project
Description: Simulates daily stock movements (inflow/outflow) for a 120-SKU manufacturing warehouse.
             Incorporates EOQ, Safety Stock, Reorder Point (ROP) logic, and flags alerts.
"""

import os
import math
import random
import pandas as pd
import numpy as np

# Simulation settings
SIMULATION_DAYS = 180  # 6-month simulation
INVENTORY_FILE = "sample_inventory_data.csv"
OUTPUT_LOG_FILE = "daily_inventory_log.csv"
OUTPUT_SUMMARY_FILE = "inventory_simulation_summary.csv"

# Cost & policy assumptions (realistic for an Indian SME engineering warehouse)
SERVICE_LEVEL_Z = 1.65  # 95% service level
OVERSTOCK_FACTOR = 1.5  # Flag overstock if current inventory exceeds 1.5 * EOQ + Safety Stock

def calculate_eoq(annual_demand, ordering_cost, holding_cost_per_unit):
    """
    Economic Order Quantity formula: sqrt((2 * D * S) / H)
    Where D = Annual Demand, S = Ordering Cost per Order, H = Annual Holding Cost per Unit
    """
    if annual_demand <= 0 or ordering_cost <= 0 or holding_cost_per_unit <= 0:
        return 0
    return math.sqrt((2 * annual_demand * ordering_cost) / holding_cost_per_unit)

def calculate_safety_stock(avg_daily_demand, std_dev_daily_demand, avg_lead_time, std_dev_lead_time, z_score):
    """
    Standard Safety Stock formula considering both demand and lead time variability:
    SS = Z * sqrt( (Avg_LT * StdDev_Demand^2) + (Avg_Demand^2 * StdDev_LT^2) )
    """
    term1 = avg_lead_time * (std_dev_daily_demand ** 2)
    term2 = (avg_daily_demand ** 2) * (std_dev_lead_time ** 2)
    combined_std_dev = math.sqrt(term1 + term2)
    return z_score * combined_std_dev

def calculate_reorder_point(avg_daily_demand, avg_lead_time, safety_stock):
    """
    Reorder Point (ROP) formula: (Avg Daily Demand * Avg Lead Time) + Safety Stock
    """
    return (avg_daily_demand * avg_lead_time) + safety_stock

class WarehouseSKU:
    def __init__(self, row):
        self.sku_id = row['sku_id']
        self.sku_name = row['sku_name']
        self.category = row['sku_category']
        self.value_inr = row['item_value_inr']
        self.holding_cost = row['holding_cost_annual']
        self.ordering_cost = row['ordering_cost_inr']
        self.avg_lead_time = row['lead_time_days']
        self.std_lead_time = row['lead_time_std_dev']
        
        # Scaling simulated demand parameters (historical daily base)
        self.avg_daily_demand = row['avg_daily_demand']
        self.std_dev_daily_demand = row['std_dev_daily_demand']
        self.annual_demand = self.avg_daily_demand * 365
        
        # Calculate policy metrics
        self.eoq = round(calculate_eoq(self.annual_demand, self.ordering_cost, self.holding_cost))
        self.safety_stock = round(calculate_safety_stock(
            self.avg_daily_demand, self.std_dev_daily_demand,
            self.avg_lead_time, self.std_lead_time, SERVICE_LEVEL_Z
        ))
        self.reorder_point = round(calculate_reorder_point(self.avg_daily_demand, self.avg_lead_time, self.safety_stock))
        self.overstock_threshold = round((self.eoq + self.safety_stock) * OVERSTOCK_FACTOR)

        # Simulation states
        # Start with a realistic opening stock: ROP + 1.2 * Safety Stock
        self.current_stock = round(self.reorder_point + (self.safety_stock * random.uniform(0.5, 1.5)))
        self.pending_orders = []  # List of dicts: {'delivery_day': day, 'qty': qty}
        
        # Tracking metrics
        self.stockout_days = 0
        self.overstock_days = 0
        self.safety_stock_violations = 0
        self.total_orders_placed = 0
        self.total_units_ordered = 0
        self.total_demand_received = 0
        self.total_demand_met = 0
        
        # Daily history for logs
        self.history = []

    def simulate_day(self, day_num):
        # 1. Process arrivals (Inflow)
        arrived_qty = 0
        remaining_orders = []
        for order in self.pending_orders:
            if order['delivery_day'] <= day_num:
                arrived_qty += order['qty']
            else:
                remaining_orders.append(order)
        self.pending_orders = remaining_orders
        
        self.current_stock += arrived_qty

        # 2. Daily Outflow (Demand)
        # Model daily demand as normal distribution (cannot be negative)
        daily_demand = max(0, int(round(np.random.normal(self.avg_daily_demand, self.std_dev_daily_demand))))
        self.total_demand_received += daily_demand
        
        actual_sales = min(daily_demand, self.current_stock)
        self.current_stock -= actual_sales
        self.total_demand_met += actual_sales

        # 3. Assess Alerts
        is_stockout = False
        is_overstock = False
        is_ss_violation = False
        
        if daily_demand > actual_sales:
            self.stockout_days += 1
            is_stockout = True
        
        if self.current_stock > self.overstock_threshold:
            self.overstock_days += 1
            is_overstock = True
            
        if self.current_stock < self.safety_stock:
            self.safety_stock_violations += 1
            is_ss_violation = True

        # 4. Trigger Reorder Point logic (Order Placement)
        # Check if we should place an order.
        # Only place if: (Current Stock + Total Pending Quantity) <= ROP
        total_pipeline = sum(order['qty'] for order in self.pending_orders)
        order_placed = False
        order_qty = 0
        
        if (self.current_stock + total_pipeline) <= self.reorder_point:
            # Place order of size EOQ (minimum order quantity of 1)
            order_qty = max(1, self.eoq)
            # Simulate actual lead time with normal distribution (minimum 1 day)
            actual_lt = max(1, int(round(np.random.normal(self.avg_lead_time, self.std_lead_time))))
            
            self.pending_orders.append({
                'delivery_day': day_num + actual_lt,
                'qty': order_qty
            })
            self.total_orders_placed += 1
            self.total_units_ordered += order_qty
            order_placed = True

        # Record daily state
        self.history.append({
            'day': day_num,
            'sku_id': self.sku_id,
            'sku_name': self.sku_name,
            'category': self.category,
            'opening_stock': self.current_stock + actual_sales - arrived_qty,
            'arrived_qty': arrived_qty,
            'daily_demand': daily_demand,
            'daily_sales': actual_sales,
            'closing_stock': self.current_stock,
            'order_placed': order_placed,
            'order_qty': order_qty if order_placed else 0,
            'is_stockout': is_stockout,
            'is_overstock': is_overstock,
            'is_ss_violation': is_ss_violation
        })

def run_inventory_simulation():
    if not os.path.exists(INVENTORY_FILE):
        print(f"Error: {INVENTORY_FILE} not found. Please run generate_data.py first.")
        return
        
    df = pd.read_csv(INVENTORY_FILE)
    warehouse_skus = [WarehouseSKU(row) for _, row in df.iterrows()]
    
    print(f"Loaded {len(warehouse_skus)} SKUs. Starting 180-day simulation...")
    
    # Run simulation day by day
    all_daily_logs = []
    for day in range(1, SIMULATION_DAYS + 1):
        for sku in warehouse_skus:
            sku.simulate_day(day)
            all_daily_logs.append(sku.history[-1])

    # Convert daily logs to DataFrame and save
    daily_logs_df = pd.DataFrame(all_daily_logs)
    daily_logs_df.to_csv(OUTPUT_LOG_FILE, index=False)
    print(f"Daily logs successfully saved to '{OUTPUT_LOG_FILE}'.")
    
    # Calculate KPIs for each SKU
    kpi_records = []
    total_value_held_sum = 0
    total_sales_value_sum = 0
    
    for sku in warehouse_skus:
        avg_stock = np.mean([h['closing_stock'] for h in sku.history])
        avg_inv_val = avg_stock * sku.value_inr
        total_demand = sku.total_demand_received
        total_met = sku.total_demand_met
        service_level = (total_met / total_demand * 100) if total_demand > 0 else 100
        
        # Scaling 180-day sales to annual Cost of Goods Sold (COGS)
        cogs_sim = total_met * sku.value_inr
        annualized_cogs = cogs_sim * (365 / SIMULATION_DAYS)
        
        # Inventory Turnover Ratio = Annual COGS / Average Inventory Value
        itr = (annualized_cogs / avg_inv_val) if avg_inv_val > 0 else 0
        
        # Days Sales of Inventory (DSI) = 365 / ITR
        dsi = (365 / itr) if itr > 0 else np.nan

        kpi_records.append({
            'sku_id': sku.sku_id,
            'sku_name': sku.sku_name,
            'category': sku.category,
            'unit_value_inr': sku.value_inr,
            'eoq': sku.eoq,
            'safety_stock': sku.safety_stock,
            'reorder_point': sku.reorder_point,
            'avg_inventory_qty': round(avg_stock, 1),
            'avg_inventory_value_inr': round(avg_inv_val, 2),
            'service_level_percent': round(service_level, 2),
            'stockout_days': sku.stockout_days,
            'overstock_days': sku.overstock_days,
            'safety_stock_violations': sku.safety_stock_violations,
            'orders_placed': sku.total_orders_placed,
            'inventory_turnover_ratio': round(itr, 2),
            'days_sales_of_inventory': round(dsi, 1) if not pd.isna(dsi) else "N/A"
        })

    summary_df = pd.DataFrame(kpi_records)
    summary_df.to_csv(OUTPUT_SUMMARY_FILE, index=False)
    print(f"Simulation summary KPIs saved to '{OUTPUT_SUMMARY_FILE}'.")
    
    # Console performance reporting (Resume-ready KPIs)
    print("\n==================================================")
    print("      WAREHOUSE SIMULATION OVERALL PERFORMANCE")
    print("==================================================")
    
    # 1. Service Level (Weighted by Value)
    overall_demand_val = sum(s.total_demand_received * s.value_inr for s in warehouse_skus)
    overall_met_val = sum(s.total_demand_met * s.value_inr for s in warehouse_skus)
    weighted_service_level = (overall_met_val / overall_demand_val * 100) if overall_demand_val > 0 else 100
    
    # 2. Overall Stockout Rate
    total_sku_days = len(warehouse_skus) * SIMULATION_DAYS
    total_stockout_days = sum(s.stockout_days for s in warehouse_skus)
    stockout_rate = (total_stockout_days / total_sku_days) * 100
    
    # 3. Overall Inventory Value & Turnover
    overall_avg_inv_value = summary_df['avg_inventory_value_inr'].sum()
    overall_cogs = sum(s.total_demand_met * s.value_inr for s in warehouse_skus)
    annualized_overall_cogs = overall_cogs * (365 / SIMULATION_DAYS)
    overall_itr = annualized_overall_cogs / overall_avg_inv_value if overall_avg_inv_value > 0 else 0
    overall_dsi = 365 / overall_itr if overall_itr > 0 else 0
    
    print(f"Weighted Service Level (Fill Rate):  {weighted_service_level:.2f}%")
    print(f"Overall Warehouse Stockout Rate:     {stockout_rate:.2f}%")
    print(f"Total Stockout Incidents (SKU-days): {total_stockout_days} / {total_sku_days}")
    print(f"Average Warehouse Inventory Value:   INR {overall_avg_inv_value:,.2f}")
    print(f"Annualized Cost of Goods Sold:        INR {annualized_overall_cogs:,.2f}")
    print(f"Warehouse Inventory Turnover Ratio:  {overall_itr:.2f}x")
    print(f"Days Sales of Inventory (DSI):        {overall_dsi:.1f} days")
    print("==================================================")

if __name__ == "__main__":
    # Ensure seed is set for consistency in runs
    np.random.seed(42)
    random.seed(42)
    run_inventory_simulation()
