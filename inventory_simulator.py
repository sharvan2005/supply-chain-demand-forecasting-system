# inventory_simulator.py
# Final Year BE CSE (IoT) Project - Rohan Deshmukh
# Daily stock simulation for 120 SKUs incorporating EOQ, ROP, Safety Stock, and alerts.
# Features: Fast/Slow moving SKU properties, Indian supplier lead times, stockout penalties, 
# and seasonal demand fluctuations.

import os
import math
import random
import pandas as pd
import numpy as np

# Simulation Setup
SIMULATION_DAYS = 180  # 6 months daily transactions
INVENTORY_FILE = "sample_inventory_data.csv"
OUTPUT_LOG_FILE = "daily_inventory_log.csv"
OUTPUT_SUMMARY_FILE = "inventory_simulation_summary.csv"

# Assumptions
SERVICE_LEVEL_Z = 1.65  # 95% service level
OVERSTOCK_FACTOR = 1.5  # Trigger overstock if stock > 1.5 * (EOQ + Safety Stock)

# Seasonal demand multipliers (reflects Pune manufacturing patterns: Mar/Apr peak, Jun/Jul monsoon dip)
# Month 1 (Jan): 1.0, Month 2 (Feb): 1.05, Month 3 (Mar): 1.25, Month 4 (Apr): 1.15, Month 5 (May): 0.95, Month 6 (Jun): 0.85
SEASON_MULTIPLIERS = [1.0, 1.05, 1.25, 1.15, 0.95, 0.85]

def calculate_eoq(annual_demand, ordering_cost, holding_cost_per_unit):
    # Standard EOQ Formula: sqrt((2 * Demand * Ordering_Cost) / Holding_Cost)
    if annual_demand <= 0 or ordering_cost <= 0 or holding_cost_per_unit <= 0:
        return 0
    return math.sqrt((2 * annual_demand * ordering_cost) / holding_cost_per_unit)

def calculate_safety_stock(avg_daily_demand, std_dev_daily_demand, avg_lead_time, std_dev_lead_time, z_score):
    # Standard Safety Stock Formula: SS = Z * sqrt( (LT * Std_Demand^2) + (Demand^2 * Std_LT^2) )
    term1 = avg_lead_time * (std_dev_daily_demand ** 2)
    term2 = (avg_daily_demand ** 2) * (std_dev_lead_time ** 2)
    return z_score * math.sqrt(term1 + term2)

def calculate_reorder_point(avg_daily_demand, avg_lead_time, safety_stock):
    # ROP = Demand during lead time + Safety Stock
    return (avg_daily_demand * avg_lead_time) + safety_stock

class WarehouseSKU:
    def __init__(self, row):
        self.sku_id = row['sku_id']
        self.sku_name = row['sku_name']
        self.category = row['sku_category']
        self.velocity = row['velocity_class']
        self.value_inr = row['item_value_inr']
        self.holding_pct = row['holding_cost_pct']
        
        # holding_cost_annual = carrying cost % of unit price per year
        self.holding_cost_annual = self.value_inr * (self.holding_pct / 100.0)
        self.ordering_cost = row['ordering_cost_inr']
        self.avg_lead_time = row['lead_time_days']
        self.std_lead_time = row['lead_time_std_dev']
        
        self.avg_daily_demand = row['avg_daily_demand']
        self.std_dev_daily_demand = row['std_dev_daily_demand']
        self.annual_demand = self.avg_daily_demand * 365
        self.penalty_per_unit = row['stockout_penalty_per_unit']
        
        # Calculate parameters using SCM formulas
        self.eoq = round(calculate_eoq(self.annual_demand, self.ordering_cost, self.holding_cost_annual))
        self.safety_stock = round(calculate_safety_stock(
            self.avg_daily_demand, self.std_dev_daily_demand,
            self.avg_lead_time, self.std_lead_time, SERVICE_LEVEL_Z
        ))
        self.reorder_point = round(calculate_reorder_point(self.avg_daily_demand, self.avg_lead_time, self.safety_stock))
        self.overstock_threshold = round((self.eoq + self.safety_stock) * OVERSTOCK_FACTOR)

        # Simulation states
        # Start inventory with a realistic initial value: ROP + safety stock
        self.current_stock = round(self.reorder_point + (self.safety_stock * random.uniform(0.5, 1.5)))
        self.pending_orders = []  # track outstanding purchase orders: [{'delivery_day': day, 'qty': qty}]
        
        # Performance trackers
        self.stockout_days = 0
        self.overstock_days = 0
        self.safety_stock_violations = 0
        self.total_orders = 0
        self.total_ordered_units = 0
        self.total_demand_qty = 0
        self.total_sold_qty = 0
        
        # Financial trackers
        self.total_holding_cost_inr = 0.0
        self.total_ordering_cost_inr = 0.0
        self.total_stockout_penalty_inr = 0.0
        
        self.history = []

    def simulate_day(self, day_num):
        # 1. Process incoming supply orders (Inflow)
        arrived_qty = 0
        remaining_orders = []
        for po in self.pending_orders:
            if po['delivery_day'] <= day_num:
                arrived_qty += po['qty']
            else:
                remaining_orders.append(po)
        self.pending_orders = remaining_orders
        self.current_stock += arrived_qty

        # 2. Process daily customer demand (Outflow)
        # Applying seasonality multiplier based on month index (approx 30 days per month)
        month_idx = min(5, (day_num - 1) // 30)
        season_mult = SEASON_MULTIPLIERS[month_idx]
        
        raw_demand = np.random.normal(self.avg_daily_demand, self.std_dev_daily_demand)
        daily_demand = max(0, int(round(raw_demand * season_mult)))
        self.total_demand_qty += daily_demand
        
        sales_qty = min(daily_demand, self.current_stock)
        self.current_stock -= sales_qty
        self.total_sold_qty += sales_qty

        # 3. Calculate holding cost for today
        # Holding cost = stock level * annual holding cost / 365
        daily_holding = self.current_stock * (self.holding_cost_annual / 365.0)
        self.total_holding_cost_inr += daily_holding

        # 4. Calculate stockout penalty cost if demand is unmet
        is_stockout = daily_demand > sales_qty
        unmet_qty = daily_demand - sales_qty
        daily_penalty = 0.0
        if is_stockout:
            self.stockout_days += 1
            daily_penalty = unmet_qty * self.penalty_per_unit
            self.total_stockout_penalty_inr += daily_penalty
            
        is_overstock = self.current_stock > self.overstock_threshold
        if is_overstock:
            self.overstock_days += 1
            
        is_ss_violation = self.current_stock < self.safety_stock
        if is_ss_violation:
            self.safety_stock_violations += 1

        # 5. Reorder logic
        pipeline_qty = sum(po['qty'] for po in self.pending_orders)
        order_placed = False
        order_qty = 0
        
        if (self.current_stock + pipeline_qty) <= self.reorder_point:
            order_qty = max(1, self.eoq)
            # Actual lead time varies based on supplier variability (promised vs actual)
            actual_lt = max(1, int(round(np.random.normal(self.avg_lead_time, self.std_lead_time))))
            
            self.pending_orders.append({
                'delivery_day': day_num + actual_lt,
                'qty': order_qty
            })
            self.total_orders += 1
            self.total_ordered_units += order_qty
            self.total_ordering_cost_inr += self.ordering_cost
            order_placed = True

        # Log today's activity
        self.history.append({
            'day': day_num,
            'sku_id': self.sku_id,
            'sku_name': self.sku_name,
            'category': self.category,
            'opening_stock': self.current_stock + sales_qty - arrived_qty,
            'arrived_qty': arrived_qty,
            'daily_demand': daily_demand,
            'daily_sales': sales_qty,
            'closing_stock': self.current_stock,
            'order_placed': order_placed,
            'order_qty': order_qty if order_placed else 0,
            'is_stockout': is_stockout,
            'is_overstock': is_overstock,
            'is_ss_violation': is_ss_violation,
            'daily_holding_cost_inr': round(daily_holding, 2),
            'daily_penalty_cost_inr': round(daily_penalty, 2)
        })

def run_inventory_simulation():
    if not os.path.exists(INVENTORY_FILE):
        print(f"Error: {INVENTORY_FILE} not found. Run generate_data.py first.")
        return
        
    df = pd.read_csv(INVENTORY_FILE)
    warehouse_skus = [WarehouseSKU(row) for _, row in df.iterrows()]
    
    print(f"Loaded {len(warehouse_skus)} SKUs. Starting 180-day daily simulation...")
    
    # Run simulation days
    all_daily_logs = []
    for day in range(1, SIMULATION_DAYS + 1):
        for sku in warehouse_skus:
            sku.simulate_day(day)
            all_daily_logs.append(sku.history[-1])

    # Save transaction logs to CSV
    daily_logs_df = pd.DataFrame(all_daily_logs)
    daily_logs_df.to_csv(OUTPUT_LOG_FILE, index=False)
    print(f"Daily logs saved to {OUTPUT_LOG_FILE}")
    
    # Compute summary KPIs
    kpi_records = []
    for sku in warehouse_skus:
        avg_stock = np.mean([h['closing_stock'] for h in sku.history])
        avg_inv_val = avg_stock * sku.value_inr
        
        fill_rate = (sku.total_sold_qty / sku.total_demand_qty * 100) if sku.total_demand_qty > 0 else 100
        
        # Scale COGS to annual figures
        cogs_sim = sku.total_sold_qty * sku.value_inr
        annualized_cogs = cogs_sim * (365 / SIMULATION_DAYS)
        
        # Inventory Turnover Ratio = Annual COGS / Average Inventory Value
        itr = (annualized_cogs / avg_inv_val) if avg_inv_val > 0 else 0
        dsi = (365 / itr) if itr > 0 else np.nan

        kpi_records.append({
            'sku_id': sku.sku_id,
            'sku_name': sku.sku_name,
            'category': sku.category,
            'velocity_class': sku.velocity,
            'unit_value_inr': sku.value_inr,
            'eoq': sku.eoq,
            'safety_stock': sku.safety_stock,
            'reorder_point': sku.reorder_point,
            'avg_inventory_qty': round(avg_stock, 1),
            'avg_inventory_value_inr': round(avg_inv_val, 2),
            'service_level_%': round(fill_rate, 2),
            'stockout_days': sku.stockout_days,
            'orders_placed': sku.total_orders,
            'inventory_turnover_ratio': round(itr, 2),
            'dsi_days': round(dsi, 1) if not pd.isna(dsi) else "N/A",
            'total_holding_cost_inr': round(sku.total_holding_cost_inr, 2),
            'total_ordering_cost_inr': round(sku.total_ordering_cost_inr, 2),
            'total_stockout_penalty_inr': round(sku.total_stockout_penalty_inr, 2)
        })

    summary_df = pd.DataFrame(kpi_records)
    summary_df.to_csv(OUTPUT_SUMMARY_FILE, index=False)
    print(f"Summary KPIs saved to {OUTPUT_SUMMARY_FILE}")
    
    # Overall summary stats
    demand_val_sum = sum(s.total_demand_qty * s.value_inr for s in warehouse_skus)
    sold_val_sum = sum(s.total_sold_qty * s.value_inr for s in warehouse_skus)
    weighted_fill_rate = (sold_val_sum / demand_val_sum * 100) if demand_val_sum > 0 else 100
    
    total_sku_days = len(warehouse_skus) * SIMULATION_DAYS
    total_stockout_days = sum(s.stockout_days for s in warehouse_skus)
    stockout_rate = (total_stockout_days / total_sku_days) * 100
    
    avg_inv_value = summary_df['avg_inventory_value_inr'].sum()
    overall_cogs = sum(s.total_sold_qty * s.value_inr for s in warehouse_skus)
    annualized_overall_cogs = overall_cogs * (365 / SIMULATION_DAYS)
    overall_itr = annualized_overall_cogs / avg_inv_value if avg_inv_value > 0 else 0
    overall_dsi = 365 / overall_itr if overall_itr > 0 else 0
    
    total_warehouse_holding_cost = summary_df['total_holding_cost_inr'].sum()
    total_warehouse_ordering_cost = summary_df['total_ordering_cost_inr'].sum()
    total_warehouse_penalty_cost = summary_df['total_stockout_penalty_inr'].sum()
    total_logistics_cost = total_warehouse_holding_cost + total_warehouse_ordering_cost + total_warehouse_penalty_cost
    
    print("\n" + "="*50)
    print("      WAREHOUSE SIMULATION OVERALL PERFORMANCE")
    print("="*50)
    print(f"Weighted Fill Rate (Service Level): {weighted_fill_rate:.2f}%")
    print(f"Overall Stockout Rate:              {stockout_rate:.2f}%")
    print(f"Total Stockout SKU-days:            {total_stockout_days} / {total_sku_days}")
    print(f"Average Inventory Value:            INR {avg_inv_value:,.2f}")
    print(f"Annualized COGS:                    INR {annualized_overall_cogs:,.2f}")
    print(f"Inventory Turnover Ratio:           {overall_itr:.2f}x")
    print(f"Days Sales of Inventory (DSI):      {overall_dsi:.1f} days")
    print("\n" + "-"*50)
    print("            FINANCIAL PERFORMANCE REPORT")
    print("-"*50)
    print(f"Total Carrying/Holding Cost:        INR {total_warehouse_holding_cost:,.2f}")
    print(f"Total Ordering/Procurement Cost:    INR {total_warehouse_ordering_cost:,.2f}")
    print(f"Total Stockout Penalty Cost:        INR {total_warehouse_penalty_cost:,.2f}")
    print(f"TOTAL LOGISTICS COST:               INR {total_logistics_cost:,.2f}")
    print("="*50)

if __name__ == "__main__":
    np.random.seed(42)
    random.seed(42)
    run_inventory_simulation()
