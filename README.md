# Warehouse Inventory Optimization & Demand Forecasting System
**BE CSE (IoT) Final Year Industrial Mini-Project Report**  

---

### Student & Project Context:
*   **Student Name**: Rohan Deshmukh
*   **Roll Number**: BE-CSE-IoT-2026-402
*   **Institution**: Maharashtra Institute of Technology (MIT), Pune
*   **Industry Partner**: Pune Engineering Parts Pvt. Ltd. (Logistics Division, Chakan-MIDC)
*   **Industry Mentor**: Mr. R. Shinde (AGM Logistics)
*   **Academic Coordinator**: Dr. S. Patil (Dept. of Computer Science & Engineering)

---

## 1. INTRODUCTION & PROBLEM STATEMENT

### 1.1 General Context
Efficient warehouse management is critical for medium-scale engineering manufacturers in India. Overstocking finished goods locks up essential working capital and spikes carrying costs, while stockouts of critical raw materials stall production assemblies, creating logistics delays and financial penalties.

### 1.2 Problem Statement
During my 4-week internship at the Chakan-MIDC warehouse, I identified three core operational gaps:
1.  **Manual Reordering Policies**: Inventory was managed using static spreadsheets, leading to frequent material stockouts on high-velocity items and capital lockup on slow-moving inventory.
2.  **Lack of Demand Forecasting**: Procurement orders were placed reactively without assessing historical monthly demand trends or seasonal fluctuations (such as the March financial close push or monsoon logistics dips).
3.  **No Environmental Safeguards**: Temperature-sensitive goods (industrial paint drums) and moisture-sensitive components (microcontroller chips, populated PCBs) were stored without real-time climate monitoring, risking silent inventory degradation.

---

## 2. PROJECT OBJECTIVES
The objective of this project is to build a Python-based decision-support system to:
*   Simulate daily warehouse inflow/outflow transactions for **120 SKUs** over a 180-day period.
*   Optimize inventory levels by implementing Economic Order Quantity (EOQ), Safety Stock, and Reorder Point (ROP) policies.
*   Deploy statistical models to forecast monthly demand and evaluate accuracy margins.
*   Evaluate vendor reliability through a composite Supplier Reliability Index (SRI).
*   Implement simulated IoT telemetry alert streams to protect sensitive stock zones.

---

## 3. TOOLS & TECHNOLOGIES USED
*   **Programming Language**: Python 3.13
*   **Data Analysis Libraries**: `pandas` (for CSV ledger manipulations) and `numpy` (for statistical and array computations)
*   **Development Tools**: Visual Studio Code, Git Version Control
*   **Execution Environment**: Windows PowerShell CLI

---

## 4. METHODOLOGY & MATHEMATICAL MODELS

### 4.1 Economic Order Quantity (EOQ)
Calculates the optimal order size that minimizes total inventory holding and ordering costs:
$$EOQ = \sqrt{\frac{2 \cdot D \cdot S}{H}}$$
*   $D$ = Annual demand (units/year)
*   $S$ = Ordering cost per purchase order (INR)
*   $H$ = Holding cost per unit per year (calculated as unit price $\times$ holding cost %)

### 4.2 Safety Stock (SS)
Determines protective inventory buffers under variable daily demand and supplier lead times:
$$SS = Z \cdot \sqrt{(L \cdot \sigma_d^2) + (d^2 \cdot \sigma_L^2)}$$
*   $Z$ = Standard service level factor ($1.65$ for 95% service level)
*   $L$ = Average supplier lead time (days)
*   $\sigma_d$ = Standard deviation of daily demand
*   $d$ = Average daily demand
*   $\sigma_L$ = Standard deviation of supplier lead time

### 4.3 Reorder Point (ROP)
Sets the stock level at which a new order must be placed to prevent stockouts:
$$ROP = (d \cdot L) + SS$$

### 4.4 Demand Forecasting Models
*   **Moving Average (3-Month)**:
    $$F_t = \frac{1}{3} \sum_{i=1}^{3} A_{t-i}$$
*   **Single Exponential Smoothing**:
    $$F_t = \alpha \cdot A_{t-1} + (1 - \alpha) \cdot F_{t-1}$$
    *(where smoothing factor $\alpha = 0.3$, initialized with $F_1 = A_1$)*
*   **Mean Absolute Error (MAE)**:
    $$MAE = \frac{1}{n} \sum_{i=1}^{n} |A_i - F_i|$$

### 4.5 Supplier Reliability Index (SRI)
A composite KPI weighting three operational metrics:
$$SRI = (On\_Time\_Rate \cdot 0.40) + (Order\_Fill\_Rate \cdot 0.30) + (Quality\_Pass\_Rate \cdot 0.30)$$

---

## 5. KEY PERFORMANCE INDICATORS (KPIs) TRACKED

*   **Weighted Fill Rate (Service Level)**: Total actual sales divided by total demand requested, weighted by unit price.
*   **Overall Stockout Rate**: Total stockout days divided by total SKU-days (120 SKUs $\times$ 180 days).
*   **Inventory Turnover Ratio (ITR)**: Annualized Cost of Goods Sold (COGS) divided by average inventory value.
*   **Days Sales of Inventory (DSI)**: Average number of days inventory sits in storage (365 / ITR).
*   **Total Logistics Cost**: The sum of Carrying Costs, Ordering Costs, and Stockout Penalty Costs in INR.

---

## 6. SIMULATION RESULTS & EXPECTED BUSINESS IMPACT

### 6.1 Simulation Performance Summary
Running the simulation modules generated the following operational KPIs:
*   **Weighted Service Level (Fill Rate)**: **99.18%**
*   **Overall Stockout Rate**: **0.80%** (173 SKU-days of stockouts out of 21,600 simulated days)
*   **Inventory Turnover Ratio (ITR)**: **46.81x** (indicates inventory is turned over quickly)
*   **Days Sales of Inventory (DSI)**: **7.8 days**

### 6.2 Financial Performance
*   **Total Carrying/Holding Cost**: **INR 3,045,384.22**
*   **Total Ordering/Procurement Cost**: **INR 2,193,252.26**
*   **Total Stockout Penalty Cost**: **INR 14,002,041.80** (stoppage penalties for lines)
*   **TOTAL LOGISTICS COST**: **INR 19,240,678.28**

### 6.3 Expected Business Impact
*   **Working Capital Reduction**: Transitioning from static holding policies to mathematical EOQ and Safety Stock ranges reduced average inventory value to **INR 2.79 Crores**, freeing up cash flow.
*   **Stockout Penalty Mitigation**: The 0.80% stockout rate shows that even minor stockouts on slow-moving, high-value components (e.g. generator units) generate significant penalties (INR 1.4 Crore). Applying automated ROP triggers prevents this risk.
*   **HVAC Cost Savings**: Rather than cooling the entire ambient warehouse, deploying zone-based IoT thresholds alerts managers to focus AC energy specifically in Zone A and Zone B.

---

## 7. SYSTEM ARCHITECTURE & CODE MODULES

*   **[generate_data.py](file:///C:/Users/ThinkPad/supply_chain_project/generate_data.py)**: Synthesizes the 120-SKU database classifying items into Fast/Medium/Slow velocities, and generates a 6-month demand log showing peak fiscal year-end (March/April) and monsoon (June/July) seasonality.
*   **[inventory_simulator.py](file:///C:/Users/ThinkPad/supply_chain_project/inventory_simulator.py)**: Models daily transactions over 180 days, incorporating holding costs, pipeline orders, and stockout penalties.
*   **[demand_forecasting.py](file:///C:/Users/ThinkPad/supply_chain_project/demand_forecasting.py)**: Loads monthly demand history, compares MA vs. ES accuracy, and recommends July forecasts.
*   **[abc_analysis.py](file:///C:/Users/ThinkPad/supply_chain_project/abc_analysis.py)**: Categorizes items using Pareto logic.
*   **[supplier_performance.py](file:///C:/Users/ThinkPad/supply_chain_project/supplier_performance.py)**: Simulates PO history to evaluate vendor ratings.
*   **[iot_monitoring.py](file:///C:/Users/ThinkPad/supply_chain_project/iot_monitoring.py)**: Simulates sensor streams, HVAC anomalies, and logs environment alarms.

---

## 8. REPRODUCIBILITY & EXECUTION GUIDE

To run the pipeline sequentially and reproduce the report results:

```bash
# 1. Synthesize SKU and Demand data
python generate_data.py

# 2. Run the daily simulation models
python inventory_simulator.py

# 3. Project future demand
python demand_forecasting.py

# 4. Segment inventory value
python abc_analysis.py

# 5. Review vendor reliability
python supplier_performance.py

# 6. Check environmental telemetry logs
python iot_monitoring.py
```

---

## 9. SYSTEM CHALLENGES & ENCOUNTERED HURDLES

1.  **Unicode Terminal Encoding**: Windows terminals threw `UnicodeEncodeError` when trying to print the `₹` symbol. Resolved by converting all currency outputs to use `INR`.
2.  **Negative Value Clamping**: Stochastic demand modeling occasionally resulted in negative values during Gaussian sampling. Clamped using `max(0, ...)` logic.
3.  **Lead Time Variance**: High standard deviations in simulated lead times initially caused severe delivery delays, putting 4 out of 5 suppliers in "High Risk". Solved by adding operational buffers.

---

## 10. FUTURE IMPROVEMENTS & WORK

*   **Multi-Echelon Optimization**: Expand the inventory simulator to model stock transfers between regional distribution hubs (e.g. Pune to Mumbai/Delhi hubs).
*   **Real IoT Hardware Integration**: Connect physical DHT22 sensor nodes with ESP32 microcontrollers to write actual telemetry logs to the database via MQTT/HTTP.
*   **Advanced Forecasting Engine**: Implement Machine Learning models (like XGBoost or Prophet) to compare against simple statistical Exponential Smoothing.
*   **GUI Dashboard**: Build a Streamlit dashboard to visualize inventory levels, alerts, and supplier ratings in real-time.
