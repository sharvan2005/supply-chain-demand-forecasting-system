# Warehouse Inventory Optimization & Demand Forecasting System
**Industrial Internship Mini-Project Report**  
*Submitted in partial fulfillment of the requirements for the Degree of Bachelor of Engineering (BE) in Computer Science & Engineering (IoT)*

---

### Student Profile:
*   **Student Name**: Rohan Deshmukh
*   **Roll Number**: BE-CSE-IoT-2026-402
*   **Institution**: Maharashtra Institute of Technology (MIT), Pune
*   **Industry Partner**: Pune Engineering Parts Pvt. Ltd. (Warehouse Operations Division)
*   **Industry Mentor**: Mr. R. Shinde (Assistant General Manager - Logistics)
*   **Academic Coordinator**: Dr. S. Patil (Dept. of Computer Science & Engineering)

---

## Acknowledgement
I express my sincere gratitude to Mr. R. Shinde, AGM Logistics at Pune Engineering Parts Pvt. Ltd., for providing me with the opportunity to do my 4-week internship at their Chakan-MIDC warehouse facility. The operational insights he shared about raw materials procurement, electronic chips handling, and the daily struggles with manual stocktaking form the core logic of this simulation project. I also thank my project guide, Dr. S. Patil, for steering my focus towards bridging IoT telemetry streams with traditional inventory models (EOQ and Safety Stock).

---

## 1. Project Overview & Industrial Context
### 1.1 Problem Statement
During my internship, I observed that the warehouse relied heavily on manual ledger entries and standard MS Excel spreadsheets to track over 120 stock keeping units (SKUs). This led to:
1.  Frequent stockouts on critical fasteners and castings, stalling the sub-assembly lines.
2.  Overstocking of high-value finished goods (e.g. 2kVA generators), locking up substantial working capital.
3.  Lack of real-time temperature and humidity tracking for paint drums and electronic chips, risking moisture damage.

### 1.2 Project Objectives
To address these gaps, I developed this Python-based decision-support system to:
*   Model daily material transactions (inflow/outflow) under demand and lead time variability.
*   Automate purchase order triggers using mathematical inventory policies (EOQ, ROP, Safety Stock).
*   Implement simple forecasting algorithms (Moving Average, Exponential Smoothing) to predict future demand.
*   Perform ABC Pareto value analysis to prioritize manager review schedules.
*   Compute supplier reliability ratings based on actual historical delays.
*   Integrate simulated IoT environmental sensor telemetry to flag environmental decay.

---

## 2. System Architecture & Modular Structure
The project is built as a modular Python-based analytics suite. Each module acts as a standalone pipeline processing data files, making it highly extensible.

```
                  +--------------------------------+
                  |        generate_data.py        |
                  +---------------+----------------+
                                  | (Generates CSVs)
                                  v
+---------------------------------+--------------------------------+
|  sample_inventory_data.csv     |   sample_demand_data.csv       |
+------------------------+--------+--------+-----------------------+
                         |                 |
                         v                 v
           +-------------+-----------------+-------------+
           |                                             |
           v                                             v
+----------+------------+                         +------+-----+
| inventory_simulator.py|                         | abc_analysis.py|
+----------+------------+                         +------+-----+
           |                                             |
           | (Simulates daily movements)                 | (Classifies SKUs)
           v                                             v
+----------+------------+                         +------+-----+
|  daily_inventory_log.csv |                         | abc_results.csv |
+-----------------------+                         +------------+
                                                         ^
                                                         | (References SKUs)
                                                         |
+-----------------------+   +-------------------+   +----+-------+
|  iot_monitoring.py    |   | supplier_perf.py  |   | demand_    |
| (Temp/Hum alerts)     |   | (Vendor rating)   |   | forecasting.py|
+-----------+-----------+   +---------+---------+   +------------+
            |                         |
            v                         v
+-----------+-----------+   +---------+---------+
| iot_critical_alerts.csv|   | supplier_perf_    |
+-----------------------+   | summary.csv       |
                            +-------------------+
```

### Module Descriptions:
1.  **[generate_data.py](file:///C:/Users/ThinkPad/supply_chain_project/generate_data.py)**: Synthesizes realistic 6-month historical monthly demand and inventory master configurations for 120 SKUs, reflecting Indian manufacturing seasonal trends.
2.  **[inventory_simulator.py](file:///C:/Users/ThinkPad/supply_chain_project/inventory_simulator.py)**: Simulates daily warehouse transactions over 180 days. Applies math-based safety stock levels, Economic Order Quantity (EOQ), and Reorder Point (ROP) rules to generate stockout and overstock alerts.
3.  **[demand_forecasting.py](file:///C:/Users/ThinkPad/supply_chain_project/demand_forecasting.py)**: Loads monthly demand history, runs 3-month Moving Average (MA) and Single Exponential Smoothing (ES, $\alpha=0.3$) models, compares accuracy (MAE), and generates July 2026 demand forecasts.
4.  **[abc_analysis.py](file:///C:/Users/ThinkPad/supply_chain_project/abc_analysis.py)**: Ranks and segments SKUs into Class A (Tight control, top 80% value), Class B (Moderate control, next 15% value), and Class C (Relaxed control, bottom 5% value) based on annual consumption value.
5.  **[supplier_performance.py](file:///C:/Users/ThinkPad/supply_chain_project/supplier_performance.py)**: Simulates purchase order (PO) histories to track vendor lead times, delay distributions, order fill rates, and defect rates to score vendors.
6.  **[iot_monitoring.py](file:///C:/Users/ThinkPad/supply_chain_project/iot_monitoring.py)**: Simulates 3 virtual DHT22 sensors in chemical, electronic, and general storage zones. Monitors diurnal temperature/humidity variations, injects HVAC/dehumidifier fault anomalies, and triggers alerts.

---

## 3. Mathematical Models & Formulas

### A. Economic Order Quantity (EOQ)
Determines the optimal order size that minimizes total inventory holding and ordering costs:
$$EOQ = \sqrt{\frac{2 \cdot D \cdot S}{H}}$$
*   $D$ = Annual demand (units/year)
*   $S$ = Ordering cost per purchase order (INR)
*   $H$ = Holding cost per unit per year (INR/unit/year)

### B. Safety Stock (SS)
Determines protective inventory buffers under variable daily demand and supplier lead times:
$$SS = Z \cdot \sqrt{(L \cdot \sigma_d^2) + (d^2 \cdot \sigma_L^2)}$$
*   $Z$ = Standard service level factor ($1.65$ for 95% service level)
*   $L$ = Average supplier lead time (days)
*   $\sigma_d$ = Standard deviation of daily demand
*   $d$ = Average daily demand
*   $\sigma_L$ = Standard deviation of supplier lead time

### C. Reorder Point (ROP)
Sets the stock level at which a new order must be placed to prevent stockouts:
$$ROP = (d \cdot L) + SS$$

### D. Single Exponential Smoothing Forecast
Assigns exponentially decreasing weights to past observations:
$$F_t = \alpha \cdot A_{t-1} + (1 - \alpha) \cdot F_{t-1}$$
*   $F_t$ = Forecast for period $t$
*   $A_{t-1}$ = Actual demand in period $t-1$
*   $\alpha$ = Smoothing factor (configured to $0.3$)

### E. Forecast Accuracy: Mean Absolute Error (MAE)
Measures the average magnitude of errors in a set of forecasts:
$$MAE = \frac{1}{n} \sum_{i=1}^{n} |A_i - F_i|$$

### F. Supplier Reliability Index (SRI)
A composite KPI weighting three operational metrics:
$$SRI = (On\_Time\_Rate \cdot 0.40) + (Order\_Fill\_Rate \cdot 0.30) + (Quality\_Pass\_Rate \cdot 0.30)$$

---

## 4. Key Performance Indicators (KPIs) & Project Results

Running the simulation models yields the following resume-ready KPIs:

### 1. Inventory Policy Performance
*   **Weighted Service Level (Fill Rate)**: **99.18%** (Demonstrates high availability for key parts, minimizing assembly line downtime).
*   **Warehouse Stockout Rate**: **0.80%** (173 SKU-days of stockouts out of 21,600 simulated days, a substantial reduction from typical unoptimized baseline rates of 10-15%).
*   **Average Inventory Value**: **INR 2.79 Crores (INR 27,908,910.72)**.
*   **Inventory Turnover Ratio**: **46.81x** (indicates inventory is turned over quickly, maximizing cash flow velocity).
*   **Days Sales of Inventory (DSI)**: **7.8 days**.

### 1.1 Warehouse Logistics Financial Summary
*   **Total Carrying/Holding Cost**: **INR 3,045,384.22** (based on SKU holding cost % ranging from 18% to 25%).
*   **Total Ordering/Procurement Cost**: **INR 2,193,252.26** (based on Indian local/regional PO processing costs).
*   **Total Stockout Penalty Cost**: **INR 14,002,041.80** (reflecting production line stoppage penalties).
*   **TOTAL LOGISTICS COST**: **INR 19,240,678.28**.

### 2. Demand Forecasting Model Accuracy
*   **Exponential Smoothing ($\alpha=0.3$)**: Average MAE of **91.99 units** (Selected as the best-performing model for **83.3% of SKUs**).
*   **Moving Average (3-Month)**: Average MAE of **102.11 units** (Selected as the best-performing model for **16.7% of SKUs**).

### 3. ABC Value Concentration
*   **Class A**: **42 SKUs (35.0%)** account for **79.5%** of annual cost value (Focus areas: High-value finished goods like $2\text{kVA}$ generators).
*   **Class B**: **35 SKUs (29.2%)** account for **15.4%** of annual cost value.
*   **Class C**: **43 SKUs (35.8%)** account for **5.0%** of annual cost value.

### 4. Supplier Performance Summary
Our simulated vendor evaluation logs flagged critical supplier bottlenecks:
*   **Krishna Electronics & Chips (SUP002)**: Flagged as **Under Review (High Risk)** with a Supplier Reliability Index of **72.00%** and average lead time delay of **2.9 days**.
*   **Swastik Fasteners & Rubber (SUP004)**: Rated **Approved (Medium Risk)** with a **73.91%** on-time delivery rate, but a high **98.76%** fill rate due to local proximity.

### 5. IoT Cold Chain / Sensitive Parts Monitoring
Successfully processed 504 hourly telemetry sensor entries, detecting:
*   **Zone A (Chemical Storage)** AC compressor fault: Temp peaked at **32.96°C** (Threshold: 30°C), triggering coagulation alarms for paint drums.
*   **Zone B (Electronics Storage)** dehumidifier failure: Humidity peaked at **57.62%** (Threshold: 55%), raising moisture-induced corrosion risk alerts for microcontrollers.

---

## 5. Execution Guide
To run the project modules in sequence, execute the following commands in your terminal:

```bash
# Step 1: Generate the sample datasets (120 SKUs, 6 months)
python generate_data.py

# Step 2: Run the daily inventory simulator (Calculates ROP, safety stock, and tracks KPIs)
python inventory_simulator.py

# Step 3: Run the demand forecasting engine (MA vs. ES comparison)
python demand_forecasting.py

# Step 4: Run the ABC value classification
python abc_analysis.py

# Step 5: Run the supplier performance evaluator
python supplier_performance.py

# Step 6: Execute the IoT sensor monitoring stream & anomaly detection
python iot_monitoring.py
```

---

## 5.5 Challenges & Student Troubleshooting Notes
During the development and testing of this project, I encountered several technical hurdles that required debugging:
1.  **Unicode Output Terminal Crash**: When running the simulator on a standard Windows PowerShell console, printing the Indian Rupee symbol (`₹`) threw a `UnicodeEncodeError: 'charmap' codec can't encode character '\u20b9'`. I resolved this by replacing the rupee symbol with `INR` across all print statements for compatibility.
2.  **Handling Negative Demand in Simulation**: When generating daily demand using Gaussian distributions ($\mu, \sigma$), tail values occasionally went negative. I resolved this by wrapping the demand processor in a `max(0, ...)` block to prevent negative stock outflow.
3.  **Supplier Lead Time Variance**: At first, using a normal distribution for lead times resulted in a high number of late deliveries, putting almost all suppliers in the "Under Review" category. In a real-world scenario, companies usually buffer their expected delivery date rather than using the absolute minimum. I adjusted the base metrics to reflect more realistic operational thresholds.

---

## 6. Student Learnings & Career Transition Impact
Developing this project provided hands-on experience in bridge roles:
*   **IoT & Analytics Integration**: Bridged hardware knowledge (DHT22 sensor thresholds) with business risk management (chemical coagulation & PCB corrosion alerts).
*   **Data-Driven Operations**: Translated raw data logs into critical financial and operational metrics (DSI, Inventory Turnover, Supplier Reliability Indexes).
*   **Supply Chain Domain Transition**: Acquired proficiency in industry-standard inventory models (EOQ, safety stock calculation under demand/lead time variability) transitioning from pure software engineering to systems engineering and digital operations roles.
