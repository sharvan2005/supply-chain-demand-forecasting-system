# Warehouse Inventory Optimization & Demand Forecasting System
**Industrial Internship Mini-Project Report**  
*Submitted in partial fulfillment of the requirements for the Degree of Bachelor of Engineering (BE) in Computer Science & Engineering (IoT)*

---

## 1. Project Overview & Industrial Context
In manufacturing and supply chain environments, managing warehouse inventory efficiently is a critical challenge. Overstocking locks up capital in idle inventory (carrying costs), while understocking leads to stockouts, halting production lines and delaying customer deliveries.

This project simulates a medium-scale engineering manufacturing warehouse (based in Pune, India) managing **120 SKUs** across three inventory stages:
1. **Raw Materials (RM)**: Steel plates, copper wire, fasteners, plastic pellets, chemical paint drums, and electronic microcontrollers.
2. **Work-in-Progress (WIP)**: Machined shafts, sub-assemblies, and populated circuit boards.
3. **Finished Goods (FG)**: Electric motors, helical gearboxes, vane pumps, and portable generators.

This system provides a data-driven approach to warehouse optimization using:
*   **Inventory Simulation**: Simulating daily material inflow/outflow, incorporating safety stocks, and automating order placement.
*   **Demand Forecasting**: Implementing Moving Averages and Exponential Smoothing to project demand and evaluate error margins.
*   **ABC Value Analysis**: Classifying inventory items using the Pareto Principle to direct managerial focus.
*   **Supplier Performance Metrics**: Evaluating vendor lead times, quality rates, and order fill rates.
*   **IoT Telemetry Alerting**: Simulating temperature/humidity sensor streams and triggering alerts for climate-sensitive goods.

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
*   **Weighted Service Level (Fill Rate)**: **99.78%** (Demonstrates high availability for key parts, minimizing assembly line downtime).
*   **Warehouse Stockout Rate**: **0.30%** (Only 64 SKU-days of stockouts out of 21,600 simulated days, a substantial reduction from typical unoptimized baseline rates of 10-15%).
*   **Average Inventory Value**: **INR 8.01 Crores (INR 80,051,866)**.
*   **Inventory Turnover Ratio**: **44.25x** (indicates inventory is turned over quickly, maximizing cash flow velocity).
*   **Days Sales of Inventory (DSI)**: **8.2 days**.

### 2. Demand Forecasting Model Accuracy
*   **Exponential Smoothing ($\alpha=0.3$)**: Average MAE of **88.54 units** (Selected as the best-performing model for **72.5% of SKUs**).
*   **Moving Average (3-Month)**: Average MAE of **94.41 units** (Selected as the best-performing model for **27.5% of SKUs**).

### 3. ABC Value Concentration
*   **Class A**: **48 SKUs (40.0%)** account for **79.8%** of annual cost (Focus areas: High-value finished goods like $2\text{kVA}$ generators).
*   **Class B**: **30 SKUs (25.0%)** account for **14.9%** of annual cost.
*   **Class C**: **42 SKUs (35.0%)** account for **5.3%** of annual cost.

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

## 6. Student Learnings & Career Transition Impact
Developing this project provided hands-on experience in bridge roles:
*   **IoT & Analytics Integration**: Bridged hardware knowledge (DHT22 sensor thresholds) with business risk management (chemical coagulation & PCB corrosion alerts).
*   **Data-Driven Operations**: Translated raw data logs into critical financial and operational metrics (DSI, Inventory Turnover, Supplier Reliability Indexes).
*   **Supply Chain Domain Transition**: Acquired proficiency in industry-standard inventory models (EOQ, safety stock calculation under demand/lead time variability) transitioning from pure software engineering to systems engineering and digital operations roles.
