# generate_data.py
# Final Year BE CSE (IoT) Project - Rohan Deshmukh
# Generates realistic SKU master data and 6-month historical demand logs in INR.
# Includes velocity classes (Fast, Medium, Slow) and Indian seasonality.

import pandas as pd
import numpy as np
import random

# For reproducibility
np.random.seed(42)
random.seed(42)

# Templates for realistic engineering components
rm_templates = [
    ("RM_STL_PLATE", "Steel Plate 10mm", "Fast"),
    ("RM_COP_WIRE", "Copper Coil 2.5mm", "Medium"),
    ("RM_AL_SHEET", "Aluminium Sheet 2mm", "Medium"),
    ("RM_FAST_M12", "Hex Bolt M12 x 50", "Fast"),
    ("RM_PLAS_PEL", "PP Plastic Pellets (kg)", "Fast"),
    ("RM_RUB_SEAL", "NBR O-Ring Seal 50mm", "Fast"),
    ("RM_PNT_DRUM", "Industrial Grey Paint (20L)", "Medium"),
    ("RM_BRS_ROD", "Brass Hex Rod 1inch", "Medium"),
    ("RM_CAST_HSG", "Unmachined Gear Casing", "Slow"),
    ("RM_ELEC_CHIP", "Microcontroller Unit IC", "Slow")
]

wip_templates = [
    ("WP_SHF_MACH", "Machined Rotary Shaft", "Medium"),
    ("WP_GEAR_SUB", "Helical Gear Assembly", "Slow"),
    ("WP_STAT_WDG", "Wound Motor Stator", "Medium"),
    ("WP_PCB_ASSY", "Populated Control Board", "Medium"),
    ("WP_PUMP_ROT", "Pump Rotor Sub-assembly", "Medium"),
    ("WP_VALV_BDY", "Machined Valve Body", "Medium"),
    ("WP_HYD_CYL", "Honed Hydraulic Cylinder", "Slow"),
    ("WP_BRKT_WLD", "Welded Mounting Bracket", "Fast")
]

fg_templates = [
    ("FG_MTR_05HP", "0.5 HP AC Induction Motor", "Medium"),
    ("FG_GBX_H20", "Helical Gearbox H20", "Slow"),
    ("FG_PMP_V30", "Vane Pump V30", "Medium"),
    ("FG_VLV_C100", "Control Valve C100", "Medium"),
    ("FG_GEN_2KVA", "Portable Generator 2kVA", "Slow"),
    ("FG_BLW_IND", "Industrial Exhaust Blower", "Medium")
]

skus = []

# Helper to populate SKU parameters based on Velocity class
def get_sku_params(velocity_class, base_val):
    if velocity_class == "Fast":
        # Fast: low value, high demand, fast local lead time, lower holding %, lower penalty
        val = round(base_val * random.uniform(0.1, 0.4), 2)
        val = max(10.0, val) # minimum 10 INR
        holding_pct = round(random.uniform(18.0, 20.0), 1)
        ordering_cost = round(random.uniform(300.0, 600.0), 2)
        lead_time = random.randint(3, 5) # 3-5 days
        lt_std = round(random.uniform(0.4, 0.8), 2)
        avg_demand = round(random.uniform(25.0, 80.0), 1)
        std_demand = round(avg_demand * random.uniform(0.15, 0.25), 2)
        stockout_penalty = round(val * 1.5, 2)
    elif velocity_class == "Medium":
        # Medium: medium value, medium demand, standard lead time (5-8 days)
        val = round(base_val * random.uniform(0.6, 1.3), 2)
        holding_pct = round(random.uniform(20.0, 22.0), 1)
        ordering_cost = round(random.uniform(800.0, 1500.0), 2)
        lead_time = random.randint(5, 8) # 5-8 days
        lt_std = round(random.uniform(0.8, 1.5), 2)
        avg_demand = round(random.uniform(5.0, 25.0), 1)
        std_demand = round(avg_demand * random.uniform(0.1, 0.2), 2)
        stockout_penalty = round(val * 2.2, 2)
    else: # Slow-moving
        # Slow: high value, low demand, long lead time (8-12 days), import/critical, high holding cost %, high penalty
        val = round(base_val * random.uniform(1.8, 3.5), 2)
        holding_pct = round(random.uniform(22.0, 25.0), 1)
        ordering_cost = round(random.uniform(2000.0, 4500.0), 2)
        lead_time = random.randint(8, 12) # 8-12 days
        lt_std = round(random.uniform(1.5, 2.8), 2)
        avg_demand = round(random.uniform(0.5, 4.0), 1)
        std_demand = round(avg_demand * random.uniform(0.25, 0.4), 2)
        stockout_penalty = round(val * 3.5, 2) # stalling assembly line
        
    return val, holding_pct, ordering_cost, lead_time, lt_std, avg_demand, std_demand, stockout_penalty

# 1. Generate Raw Materials (50)
for i in range(1, 51):
    template = rm_templates[(i-1) % len(rm_templates)]
    sku_id = f"{template[0]}_{i:03d}"
    sku_name = f"{template[1]} (Batch {i})"
    base_val = 1500 if "PLATE" in template[0] or "ROD" in template[0] or "HSG" in template[0] else 300
    
    val, holding_pct, ord_cost, lt, lt_std, avg_d, std_d, penalty = get_sku_params(template[2], base_val)
    
    skus.append({
        "sku_id": sku_id,
        "sku_name": sku_name,
        "sku_category": "Raw Material",
        "velocity_class": template[2],
        "item_value_inr": val,
        "holding_cost_pct": holding_pct,
        "ordering_cost_inr": ord_cost,
        "lead_time_days": lt,
        "lead_time_std_dev": lt_std,
        "avg_daily_demand": avg_d,
        "std_dev_daily_demand": std_d,
        "stockout_penalty_per_unit": penalty
    })

# 2. Generate WIP (40)
for i in range(1, 41):
    template = wip_templates[(i-1) % len(wip_templates)]
    sku_id = f"{template[0]}_{i:03d}"
    sku_name = f"{template[1]} (Batch {i})"
    base_val = 2500 if "GEAR" in template[0] or "CYL" in template[0] else 1000
    
    val, holding_pct, ord_cost, lt, lt_std, avg_d, std_d, penalty = get_sku_params(template[2], base_val)
    
    skus.append({
        "sku_id": sku_id,
        "sku_name": sku_name,
        "sku_category": "Work-in-Progress",
        "velocity_class": template[2],
        "item_value_inr": val,
        "holding_cost_pct": holding_pct,
        "ordering_cost_inr": ord_cost,
        "lead_time_days": lt,
        "lead_time_std_dev": lt_std,
        "avg_daily_demand": avg_d,
        "std_dev_daily_demand": std_d,
        "stockout_penalty_per_unit": penalty
    })

# 3. Generate Finished Goods (30)
for i in range(1, 31):
    template = fg_templates[(i-1) % len(fg_templates)]
    sku_id = f"{template[0]}_{i:03d}"
    sku_name = f"{template[1]} (Batch {i})"
    base_val = 15000 if "GBX" in template[0] or "GEN" in template[0] else 6000
    
    val, holding_pct, ord_cost, lt, lt_std, avg_d, std_d, penalty = get_sku_params(template[2], base_val)
    
    skus.append({
        "sku_id": sku_id,
        "sku_name": sku_name,
        "sku_category": "Finished Goods",
        "velocity_class": template[2],
        "item_value_inr": val,
        "holding_cost_pct": holding_pct,
        "ordering_cost_inr": ord_cost,
        "lead_time_days": lt,
        "lead_time_std_dev": lt_std,
        "avg_daily_demand": avg_d,
        "std_dev_daily_demand": std_d,
        "stockout_penalty_per_unit": penalty
    })

inventory_df = pd.DataFrame(skus)
inventory_df.to_csv("sample_inventory_data.csv", index=False)
print("Saved 120 SKUs to sample_inventory_data.csv")

# Generate 6-month demand logs (Jan 2026 to Jun 2026)
months = pd.date_range(start="2026-01-01", end="2026-06-01", freq="MS")
demand_records = []

# Seasonality multipliers:
# Jan: 1.0, Feb: 1.05, Mar: 1.25 (FY-end closing), Apr: 1.15, May: 0.95, Jun: 0.85 (Monsoon)
season_map = {1: 1.0, 2: 1.05, 3: 1.25, 4: 1.15, 5: 0.95, 6: 0.85}

for index, row in inventory_df.iterrows():
    sku_id = row["sku_id"]
    sku_cat = row["sku_category"]
    avg_daily = row["avg_daily_demand"]
    std_daily = row["std_dev_daily_demand"]
    
    for month in months:
        days_in_month = month.days_in_month
        monthly_mean = days_in_month * avg_daily
        monthly_std = np.sqrt(days_in_month) * std_daily
        
        seasonality = season_map[month.month]
        demand_qty = max(1, int(round(np.random.normal(monthly_mean, monthly_std) * seasonality)))
        
        demand_records.append({
            "sku_id": sku_id,
            "sku_category": sku_cat,
            "date": month.strftime("%Y-%m-%d"),
            "demand_qty": demand_qty
        })

demand_df = pd.DataFrame(demand_records)
demand_df.to_csv("sample_demand_data.csv", index=False)
print("Saved 720 demand records to sample_demand_data.csv")
