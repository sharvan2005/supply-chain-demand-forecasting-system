import pandas as pd
import numpy as np
import random

# Set random seed for reproducibility
np.random.seed(42)
random.seed(42)

# Define categories and items
rm_templates = [
    ("RM_STL_PLATE", "Steel Plate 10mm", 1200, 3000, 15, 2.5),
    ("RM_COP_WIRE", "Copper Coil 2.5mm", 850, 2000, 10, 1.5),
    ("RM_AL_SHEET", "Aluminium Sheet 2mm", 950, 2500, 12, 2.0),
    ("RM_FAST_M12", "Hex Bolt M12 x 50", 15, 500, 5, 1.0),
    ("RM_PLAS_PEL", "PP Plastic Pellets (kg)", 120, 1200, 7, 1.2),
    ("RM_RUB_SEAL", "NBR O-Ring Seal 50mm", 35, 600, 6, 1.0),
    ("RM_PNT_DRUM", "Industrial Grey Paint (20L)", 4500, 1500, 8, 1.5),
    ("RM_BRS_ROD", "Brass Hex Rod 1inch", 1800, 3000, 14, 2.0),
    ("RM_CAST_HSG", "Unmachined Gear Casing", 3500, 4000, 20, 3.0),
    ("RM_ELEC_CHIP", "Microcontroller Unit IC", 250, 1000, 30, 5.0)  # long lead time (import)
]

wip_templates = [
    ("WP_SHF_MACH", "Machined Rotary Shaft", 2200, 1500, 4, 1.0),
    ("WP_GEAR_SUB", "Helical Gear Assembly", 4500, 1800, 5, 1.2),
    ("WP_STAT_WDG", "Wound Motor Stator", 3200, 1200, 3, 0.8),
    ("WP_PCB_ASSY", "Populated Control Board", 1800, 1000, 6, 1.5),
    ("WP_PUMP_ROT", "Pump Rotor Sub-assembly", 5500, 2000, 5, 1.0),
    ("WP_VALV_BDY", "Machined Valve Body", 2800, 1500, 4, 0.9),
    ("WP_HYD_CYL", "Honed Hydraulic Cylinder", 7500, 2500, 7, 1.5),
    ("WP_BRKT_WLD", "Welded Mounting Bracket", 650, 800, 3, 0.5)
]

fg_templates = [
    ("FG_MTR_05HP", "0.5 HP AC Induction Motor", 8500, 3000, 5, 1.0),
    ("FG_GBX_H20", "Helical Gearbox H20", 25000, 5000, 8, 1.8),
    ("FG_PMP_V30", "Vane Pump V30", 18000, 4000, 6, 1.2),
    ("FG_VLV_C100", "Control Valve C100", 12000, 3500, 7, 1.5),
    ("FG_GEN_2KVA", "Portable Generator 2kVA", 45000, 6000, 12, 2.5),
    ("FG_BLW_IND", "Industrial Exhaust Blower", 15000, 4000, 10, 2.0)
]

# Generate 120 SKUs: 50 Raw Materials, 40 WIP, 30 Finished Goods
skus = []

# Generate RMs (50)
for i in range(1, 51):
    template = rm_templates[(i-1) % len(rm_templates)]
    sku_id = f"{template[0]}_{i:03d}"
    sku_name = f"{template[1]} (Batch {i})"
    value = round(template[2] * random.uniform(0.85, 1.25), 2)
    ord_cost = round(template[3] * random.uniform(0.9, 1.1), 2)
    holding_cost = round(value * 0.20, 2)  # 20% annual carrying cost
    lead_time = template[4] + random.randint(-2, 3)
    lead_time = max(3, lead_time)
    lt_std = round(template[5] * random.uniform(0.8, 1.2), 2)
    avg_demand = round(random.uniform(10, 60), 1)
    std_demand = round(avg_demand * random.uniform(0.15, 0.35), 2)
    skus.append({
        "sku_id": sku_id,
        "sku_name": sku_name,
        "sku_category": "Raw Material",
        "item_value_inr": value,
        "holding_cost_annual": holding_cost,
        "ordering_cost_inr": ord_cost,
        "lead_time_days": lead_time,
        "lead_time_std_dev": lt_std,
        "avg_daily_demand": avg_demand,
        "std_dev_daily_demand": std_demand
    })

# Generate WIP (40)
for i in range(1, 41):
    template = wip_templates[(i-1) % len(wip_templates)]
    sku_id = f"{template[0]}_{i:03d}"
    sku_name = f"{template[1]} (Batch {i})"
    value = round(template[2] * random.uniform(0.85, 1.25), 2)
    ord_cost = round(template[3] * random.uniform(0.9, 1.1), 2)
    holding_cost = round(value * 0.18, 2)  # 18% annual carrying cost
    lead_time = template[4] + random.randint(-1, 2)
    lead_time = max(2, lead_time)
    lt_std = round(template[5] * random.uniform(0.8, 1.2), 2)
    avg_demand = round(random.uniform(5, 30), 1)
    std_demand = round(avg_demand * random.uniform(0.1, 0.25), 2)
    skus.append({
        "sku_id": sku_id,
        "sku_name": sku_name,
        "sku_category": "Work-in-Progress",
        "item_value_inr": value,
        "holding_cost_annual": holding_cost,
        "ordering_cost_inr": ord_cost,
        "lead_time_days": lead_time,
        "lead_time_std_dev": lt_std,
        "avg_daily_demand": avg_demand,
        "std_dev_daily_demand": std_demand
    })

# Generate FG (30)
for i in range(1, 31):
    template = fg_templates[(i-1) % len(fg_templates)]
    sku_id = f"{template[0]}_{i:03d}"
    sku_name = f"{template[1]} (Batch {i})"
    value = round(template[2] * random.uniform(0.85, 1.25), 2)
    ord_cost = round(template[3] * random.uniform(0.9, 1.1), 2)
    holding_cost = round(value * 0.22, 2)  # 22% annual carrying cost
    lead_time = template[4] + random.randint(-2, 2)
    lead_time = max(3, lead_time)
    lt_std = round(template[5] * random.uniform(0.8, 1.2), 2)
    avg_demand = round(random.uniform(2, 15), 1)
    std_demand = round(avg_demand * random.uniform(0.2, 0.4), 2)
    skus.append({
        "sku_id": sku_id,
        "sku_name": sku_name,
        "sku_category": "Finished Goods",
        "item_value_inr": value,
        "holding_cost_annual": holding_cost,
        "ordering_cost_inr": ord_cost,
        "lead_time_days": lead_time,
        "lead_time_std_dev": lt_std,
        "avg_daily_demand": avg_demand,
        "std_dev_daily_demand": std_demand
    })

# Convert to DataFrame and save
inventory_df = pd.DataFrame(skus)
inventory_df.to_csv("sample_inventory_data.csv", index=False)
print("Saved 120 SKUs to sample_inventory_data.csv")

# Generate 6-month demand data (Jan 2026 to Jun 2026)
months = pd.date_range(start="2026-01-01", end="2026-06-01", freq="MS")
demand_records = []

for index, row in inventory_df.iterrows():
    sku_id = row["sku_id"]
    sku_cat = row["sku_category"]
    avg_daily = row["avg_daily_demand"]
    std_daily = row["std_dev_daily_demand"]
    
    # Generate realistic demand for each of the 6 months
    for month in months:
        days_in_month = month.days_in_month
        monthly_mean = days_in_month * avg_daily
        monthly_std = np.sqrt(days_in_month) * std_daily
        
        seasonality = 1.0
        if month.month in [3, 4]:
            seasonality = 1.15  # FY-end push
        elif month.month in [5, 6]:
            seasonality = 0.90  # monsoon start
            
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
