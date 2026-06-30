# iot_monitoring.py
# Final Year BE CSE (IoT) Project - Rohan Deshmukh
# Simulates warehouse DHT22 telemetry data and fires environmental threshold alerts

import os
import random
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

# Files
TELEMETRY_LOG_FILE = "warehouse_sensor_telemetry.csv"
ALERTS_LOG_FILE = "iot_critical_alerts.csv"

# Configure seed
random.seed(42)
np.random.seed(42)

# Environmental Zones and sensitive stock parameters
# Zone A: chemical paint drums need to stay under 30 degrees C
# Zone B: electronic components (microcontrollers/PCBs) need low humidity (< 55%) to avoid oxidation
ZONES = {
    "ZONE_A": {
        "name": "Chemical & Paint Storage",
        "sensor_id": "SEN_TEMPHUM_101",
        "base_temp": 22.0,
        "base_hum": 50.0,
        "critical_temp_max": 30.0,
        "critical_hum_max": 75.0
    },
    "ZONE_B": {
        "name": "Electronics Storage Bin",
        "sensor_id": "SEN_TEMPHUM_102",
        "base_temp": 20.0,
        "base_hum": 42.0,
        "critical_temp_max": 28.0,
        "critical_hum_max": 55.0
    },
    "ZONE_C": {
        "name": "Ambient General Storage",
        "sensor_id": "SEN_TEMPHUM_103",
        "base_temp": 29.0,
        "base_hum": 60.0,
        "critical_temp_max": 45.0,
        "critical_hum_max": 90.0
    }
}

def simulate_iot_telemetry(hours=168):
    # Simulates hourly telemetry log data for 1 week (168 hours)
    start_time = datetime(2026, 6, 20, 0, 0, 0)
    records = []
    
    for h in range(hours):
        current_time = start_time + timedelta(hours=h)
        hour_of_day = current_time.hour
        
        # Diurnal weather cycle simulation: warmer during the day, cooler at night
        # Using sine wave for basic temperature and humidity inverse fluctuation
        diurnal_temp = 3.0 * np.sin((hour_of_day - 9) * 2 * np.pi / 24)
        diurnal_hum = -5.0 * np.sin((hour_of_day - 9) * 2 * np.pi / 24)
        
        for zone_key, info in ZONES.items():
            temp = info['base_temp'] + diurnal_temp + random.uniform(-0.8, 0.8)
            hum = info['base_hum'] + diurnal_hum + random.uniform(-2.0, 2.0)
            
            # --- Injected HVAC Anomalies (Simulating equipment failure) ---
            # 1. Zone A: AC unit failure on Day 4 (Hours 72 to 84)
            if zone_key == "ZONE_A" and 72 <= h <= 84:
                temp += (h - 72) * 0.8 # Temperature rises steadily
                
            # 2. Zone B: Dehumidifier failure on Day 6 (Hours 120 to 132)
            if zone_key == "ZONE_B" and 120 <= h <= 132:
                hum += (h - 120) * 1.5 # Humidity increases steadily
                
            # Keep values within physical limits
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
    print(f"Logged {len(df)} telemetry points to {TELEMETRY_LOG_FILE}")
    return df

def analyze_telemetry_and_alert():
    if os.path.exists(TELEMETRY_LOG_FILE):
        df = pd.read_csv(TELEMETRY_LOG_FILE)
    else:
        df = simulate_iot_telemetry()
        
    alerts = []
    
    # Process rows and check thresholds
    for index, row in df.iterrows():
        zone_key = row['zone']
        info = ZONES[zone_key]
        temp = row['temperature_celsius']
        hum = row['humidity_percent']
        timestamp = row['timestamp']
        
        # Check temperature thresholds
        if temp > info['critical_temp_max']:
            alerts.append({
                "timestamp": timestamp,
                "zone": zone_key,
                "zone_name": info['name'],
                "sensor_id": info['sensor_id'],
                "parameter": "Temperature",
                "value": temp,
                "threshold": info['critical_temp_max'],
                "exceeded_by": round(temp - info['critical_temp_max'], 2),
                "risk_desc": "High temperature. Paint coagulation risk in chemical storage."
            })
            
        # Check humidity thresholds
        if hum > info['critical_hum_max']:
            alerts.append({
                "timestamp": timestamp,
                "zone": zone_key,
                "zone_name": info['name'],
                "sensor_id": info['sensor_id'],
                "parameter": "Humidity",
                "value": hum,
                "threshold": info['critical_hum_max'],
                "exceeded_by": round(hum - info['critical_hum_max'], 2),
                "risk_desc": "High humidity. Corrosion risk for ICs and PCB boards."
            })
            
    alerts_df = pd.DataFrame(alerts)
    alerts_df.to_csv(ALERTS_LOG_FILE, index=False)
    
    print("\n" + "="*50)
    print("           WAREHOUSE IoT ALERTING SYSTEM")
    print("="*50)
    print(f"Total Logs Checked: {len(df)}")
    print(f"Threshold Breaches Logged: {len(alerts_df)}")
    
    if not alerts_df.empty:
        # Simple stats printout
        counts = alerts_df['zone_name'].value_counts()
        print("\nAlert Counts per Zone:")
        for z, count in counts.items():
            print(f" - {z}: {count} alerts")
            
        # Zone A Temperature Failure details
        a_temp_alerts = alerts_df[(alerts_df['zone'] == 'ZONE_A') & (alerts_df['parameter'] == 'Temperature')]
        if not a_temp_alerts.empty:
            print("\nZone A Temperature Failure:")
            print(f" - Duration: {a_temp_alerts['timestamp'].iloc[0]} to {a_temp_alerts['timestamp'].iloc[-1]}")
            print(f" - Peak Value: {a_temp_alerts['value'].max()} C (Threshold: 30 C)")
            
        # Zone B Humidity Failure details
        b_hum_alerts = alerts_df[(alerts_df['zone'] == 'ZONE_B') & (alerts_df['parameter'] == 'Humidity')]
        if not b_hum_alerts.empty:
            print("\nZone B Humidity Failure:")
            print(f" - Duration: {b_hum_alerts['timestamp'].iloc[0]} to {b_hum_alerts['timestamp'].iloc[-1]}")
            print(f" - Peak Value: {b_hum_alerts['value'].max()}% (Threshold: 55%)")
            
        print(f"\nAlarms saved to {ALERTS_LOG_FILE}")
    else:
        print("\nNo environment parameters exceeded the limits. HVAC working fine.")
    print("="*50)

if __name__ == "__main__":
    if os.path.exists(TELEMETRY_LOG_FILE):
        os.remove(TELEMETRY_LOG_FILE)
    simulate_iot_telemetry()
    analyze_telemetry_and_alert()
