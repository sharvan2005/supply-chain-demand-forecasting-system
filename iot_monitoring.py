"""
Warehouse IoT Telemetry and Environmental Monitoring
Author: Final Year BE CSE (IoT) Student
Course: Industrial Internship Mini-Project
Description: Simulates hourly temperature and humidity logs from 3 warehouse zones
             for 7 days (168 hours). Implements real-time alerting for sensitive
             SKUs (Paint, Electronics) based on threshold breaches, including simulated HVAC anomalies.
"""

import os
import random
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

# Files
TELEMETRY_LOG_FILE = "warehouse_sensor_telemetry.csv"
ALERTS_LOG_FILE = "iot_critical_alerts.csv"

# Configure random seed for reproducibility
random.seed(42)
np.random.seed(42)

# Environmental Zones and thresholds for sensitive goods
ZONES = {
    "ZONE_A": {
        "name": "Chemical & Paint Storage",
        "sensor_id": "SEN_TEMPHUM_101",
        "base_temp": 22.0,  # Controlled, target 18-25C
        "base_hum": 50.0,
        "critical_temp_max": 30.0,  # Paint coagulation threshold
        "critical_hum_max": 75.0
    },
    "ZONE_B": {
        "name": "Electronics & Semiconductor Bin",
        "sensor_id": "SEN_TEMPHUM_102",
        "base_temp": 20.0,  # Climate controlled, target 18-22C
        "base_hum": 42.0,   # Low humidity target
        "critical_temp_max": 28.0,
        "critical_hum_max": 55.0   # Moisture corrosion threshold for ICs/PCBs
    },
    "ZONE_C": {
        "name": "Ambient General Storage",
        "sensor_id": "SEN_TEMPHUM_103",
        "base_temp": 29.0,  # Indian ambient summer temperatures (no AC)
        "base_hum": 60.0,
        "critical_temp_max": 45.0,  # General machinery threshold
        "critical_hum_max": 90.0
    }
}

def simulate_iot_telemetry(hours=168):
    """
    Simulates hourly telemetry log data for 7 days.
    Includes diurnal environmental cycle and simulated equipment failure events.
    """
    start_time = datetime(2026, 6, 20, 0, 0, 0)
    records = []
    
    for h in range(hours):
        current_time = start_time + timedelta(hours=h)
        hour_of_day = current_time.hour
        
        # Diurnal temperature cycle (peaks around 3 PM, cooler at 4 AM)
        # We model this as a sine wave fluctuation
        diurnal_temp_offset = 3.0 * np.sin((hour_of_day - 9) * 2 * np.pi / 24)
        diurnal_hum_offset = -5.0 * np.sin((hour_of_day - 9) * 2 * np.pi / 24)
        
        for zone_key, info in ZONES.items():
            temp = info['base_temp'] + diurnal_temp_offset + random.uniform(-0.8, 0.8)
            hum = info['base_hum'] + diurnal_hum_offset + random.uniform(-2.0, 2.0)
            
            # --- Simulated Environmental Anomalies (HVAC Faults) ---
            # 1. Zone A: AC cooling unit compressor trip on Day 4 (Hour 72 to 84)
            if zone_key == "ZONE_A" and 72 <= h <= 84:
                # Temperature steadily rises during daytime peak
                severity_factor = (h - 72)
                temp += severity_factor * 0.8  # Max rise of ~10 degrees
                
            # 2. Zone B: Dehumidifier failure on Day 6 (Hour 120 to 132)
            if zone_key == "ZONE_B" and 120 <= h <= 132:
                # Humidity increases rapidly
                hum += (h - 120) * 1.5  # Max rise of ~18%
                
            # Ensure boundaries are realistic
            temp = max(10.0, min(50.0, temp))
            hum = max(10.0, min(100.0, hum))
            
            records.append({
                "timestamp": current_time.strftime("%Y-%m-%d %H:%M:%S"),
                "zone": zone_key,
                "zone_name": info['name'],
                "sensor_id": info['sensor_id'],
                "temperature_celsius": round(temp, 2),
                "humidity_percent": round(hum, 2)
            })
            
    df = pd.DataFrame(records)
    df.to_csv(TELEMETRY_LOG_FILE, index=False)
    print(f"Generated {len(df)} telemetry logs and saved to '{TELEMETRY_LOG_FILE}'.")
    return df

def analyze_telemetry_and_alert():
    if os.path.exists(TELEMETRY_LOG_FILE):
        df = pd.read_csv(TELEMETRY_LOG_FILE)
    else:
        df = simulate_iot_telemetry()
        
    alerts = []
    
    print("\nProcessing IoT sensor telemetry streams for environmental violations...")
    
    for index, row in df.iterrows():
        zone_key = row['zone']
        info = ZONES[zone_key]
        temp = row['temperature_celsius']
        hum = row['humidity_percent']
        timestamp = row['timestamp']
        
        # Check temperature breach
        if temp > info['critical_temp_max']:
            exceeded_by = temp - info['critical_temp_max']
            alerts.append({
                "timestamp": timestamp,
                "zone": zone_key,
                "zone_name": info['name'],
                "sensor_id": info['sensor_id'],
                "parameter": "Temperature",
                "value": temp,
                "threshold": info['critical_temp_max'],
                "exceeded_by": round(exceeded_by, 2),
                "risk_description": "High temp limit breached. Risk to chemical stability / cooling sensitive parts."
            })
            
        # Check humidity breach
        if hum > info['critical_hum_max']:
            exceeded_by = hum - info['critical_hum_max']
            alerts.append({
                "timestamp": timestamp,
                "zone": zone_key,
                "zone_name": info['name'],
                "sensor_id": info['sensor_id'],
                "parameter": "Humidity",
                "value": hum,
                "threshold": info['critical_hum_max'],
                "exceeded_by": round(exceeded_by, 2),
                "risk_description": "High humidity limit breached. Corrosion risk for ICs and PCB assemblies."
            })
            
    alerts_df = pd.DataFrame(alerts)
    alerts_df.to_csv(ALERTS_LOG_FILE, index=False)
    
    # Analyze and group alerts to present a dashboard-style report
    print("\n==================================================")
    print("           WAREHOUSE IoT ALERTING SYSTEM")
    print("==================================================")
    print(f"Total Environmental Logs Analyzed:   {len(df)}")
    print(f"Total Threshold Violations Triggered: {len(alerts_df)}")
    
    if not alerts_df.empty:
        print("\nAlert Frequency by Zone:")
        zone_counts = alerts_df['zone_name'].value_counts()
        for z, count in zone_counts.items():
            print(f" - {z}: {count} hourly alerts")
            
        print("\nAnomalous Incident Timeline Summary:")
        # Find first and last timestamp for each anomaly group
        # Zone A Temperature breach
        zone_a_temps = alerts_df[(alerts_df['zone'] == 'ZONE_A') & (alerts_df['parameter'] == 'Temperature')]
        if not zone_a_temps.empty:
            start_anom = zone_a_temps['timestamp'].iloc[0]
            end_anom = zone_a_temps['timestamp'].iloc[-1]
            max_val = zone_a_temps['value'].max()
            print(f" * Zone A HVAC Failure detected:")
            print(f"   Duration: {start_anom} to {end_anom}")
            print(f"   Peak Temperature recorded: {max_val}°C (Threshold: 30°C)")
            print(f"   Impacted Items: Paint drums (RM_PNT_DRUM_xxx)")
            
        # Zone B Humidity breach
        zone_b_hums = alerts_df[(alerts_df['zone'] == 'ZONE_B') & (alerts_df['parameter'] == 'Humidity')]
        if not zone_b_hums.empty:
            start_anom = zone_b_hums['timestamp'].iloc[0]
            end_anom = zone_b_hums['timestamp'].iloc[-1]
            max_val = zone_b_hums['value'].max()
            print(f" * Zone B Dehumidifier Failure detected:")
            print(f"   Duration: {start_anom} to {end_anom}")
            print(f"   Peak Humidity recorded: {max_val}% (Threshold: 55%)")
            print(f"   Impacted Items: Microcontrollers (RM_ELEC_CHIP_xxx), Control Boards (WP_PCB_ASSY_xxx)")
            
        print(f"\nCritical alerts logged to '{ALERTS_LOG_FILE}'.")
    else:
        print("\nNo environmental alerts triggered. HVAC and Dehumidifiers operating normally.")
    print("==================================================")

if __name__ == "__main__":
    # Remove old telemetry file if it exists to start fresh
    if os.path.exists(TELEMETRY_LOG_FILE):
        os.remove(TELEMETRY_LOG_FILE)
    simulate_iot_telemetry()
    analyze_telemetry_and_alert()
