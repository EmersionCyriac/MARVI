# Smart MARVI: Next-Generation AI Groundwater Forecaster & Agronomic Decision Support System

---

## 1. What This AI Does (In 30 Seconds)

In semi-arid rural Rajasthan, smallholder farmers face a high-stakes gamble every October at the onset of the winter Rabi sowing season:

> *"Should I plant high-value Wheat (which brings higher market returns but consumes vast amounts of water), or Mustard (which requires significantly less water), or Chickpea (which is drought-hardy)?"*

If a farmer allocates too much land to Wheat and the village aquifer runs dry in January during the critical flowering stage, the crop wilts, the harvest fails completely, and the household incurs catastrophic debt.

**Our AI solves this challenge before seeds are ever purchased.** By analyzing live well measurements, historical recession patterns, and meteorological conditions, it accurately predicts:
* **Where will the water table be in 60 days (December)?** *(Critical for vegetative growth assessment)*
* **Where will the water table be in 90 days (January)?** *(The decisive crop flowering and grain-filling gate)*

Crucially, the platform converts these hydrological depth forecasts into **actionable agricultural economics**: safe crop allocation percentages, total cultivation cost, expected net farmer profit, and groundwater productivity in both kilograms and rupees per cubic meter ($\text{kg/m}^3$ and $₹/\text{m}^3$).

---

## 2. What Changes Are We Bringing to MARVI?

The original **MARVI** (*Managing Aquifer Recharge in Village Intervention*) project was a pioneering participatory initiative that trained local villagers—**Bhujal Jankaars (BJs)**, or "groundwater barefoot researchers"—to manually record weekly well levels with sounder tapes and paper logbooks.

While traditional MARVI established strong community ownership, it operated strictly in the **past tense** (rearview mirror observation). **Smart MARVI** upgrades this participatory foundation into an **operational, forward-looking, AI-driven decision platform**:

### Traditional MARVI vs. Next-Generation Smart MARVI

| Feature | Traditional MARVI | Next-Gen Smart MARVI AI Platform |
| :--- | :--- | :--- |
| **Foresight** | **Reactive**: Only showed historical and current water levels. | **Predictive**: Delivers validated **60-day and 90-day future forecasts** before farmers buy seeds. |
| **Forecasting Tech** | None (manual human extrapolation and guesswork). | **Physics-Informed LSTM Neural Network** ($R^2 = 0.92$, average error 6–39 cm). |
| **Data Quality & Integrity** | Typo-prone (paper logs, unvalidated mobile entries, unnoticed pumping errors). | **Smart Data Guard (EKF)**: Multi-layer Extended Kalman Filter automatically catches 10x decimal typos, pump drawdowns, and sensor drifts. |
| **Agronomic Planning** | Static, generic advisories without farm-scale customization. | **Interactive "What-If" Simulator**: Farmers slide water table depth, well geometry, and land area to simulate storage in Litres and optimal crop mixes. |
| **Agricultural Economics** | Speculative or absent financial guidance. | **Dynamic Economics Dashboard**: Real-time calculation of cultivation cost, gross revenue, net margin, and depth-lift pumping energy surcharges based on **ICAR & Rajasthan Mandi MSP** benchmarks. |
| **Water Productivity** | Not tracked. | **Dual Productivity Metrics**: Tracks **Physical Water Productivity ($PWP$)** in $\text{kg/m}^3$ and **Economic Water Productivity ($EWP$)** in $₹/\text{m}^3$. |
| **Scientific Transparency** | Heuristic rules of thumb. | **Peer-Reviewed Methodological Validation**: Transparent mathematical drawer displaying **FAO-56 Penman-Monteith** crop ET and specific yield aquifer water balances. |
| **Community Integration** | Disconnected data silos. | **OurWater / MyWell Citizen-Science Bridge**: Bi-directional REST pipeline ingesting volunteer sounder readings and egressing village advisories. |
| **User Interface** | Paper logbooks, basic charts, or SMS. | **Modern GIS & Telemetry Portal**: Fast Leaflet map with pulsing status beacons, dynamic cutaway well diagrams, and zero-dead-space layout. |

---

## 3. The 8 Core Upgrades We Built

```
┌────────────────────────────────────────────────────────────────────────┐
│                        SMART MARVI ARCHITECTURE                        │
├──────────────────┬──────────────────┬──────────────────┬───────────────┤
│ 1. AI Foresight  │ 2. Data Guard    │ 3. Agronomic Sim │ 4. Economics  │
│ 60d & 90d PI-LSTM│ EKF Typo / Pump  │ Dynamic Geometry │ Cost, Revenue │
│ Physics Loss     │ Drawdown Filter  │ Litres & Hedging │ Net & EWP/PWP │
├──────────────────┴──────────────────┴──────────────────┴───────────────┤
│ 5. Scientific Validation  │ 6. OurWater REST Bridge │ 7. GIS Telemetry │
│ FAO-56 Penman-Monteith    │ Bi-Directional Pipeline │ Live 10 Stations │
└───────────────────────────┴─────────────────────────┴──────────────────┘
```

### 1. Dual-Horizon AI Forecasting (60 & 90 Days)
Instead of recording what happened last week, the system looks ahead to the two critical agricultural gates of the Rabi winter season:
* **60-Day Horizon (Pre-Sowing / Vegetative Gate)**: Evaluates root establishment and preliminary soil moisture adequacy.
* **90-Day Horizon (Flowering / Yield-Gate)**: Evaluates water availability during pollination and grain formation, when groundwater depletion causes irreversible crop death.

### 2. Physics-Informed Neural Network (Zero AI Hallucinations)
Standard data-driven AI models frequently hallucinate, predicting that groundwater mysteriously rises during dry, cloudless winter months. Smart MARVI locks physical conservation laws directly into the neural network's loss function:
$$\text{Water Table Elevation Cannot Rise When Precipitation } P = 0$$
Any unphysical prediction is penalized during training, ensuring that the model honors fundamental hydrogeological mass conservation:
$$\Delta h \propto \sum (\text{Recharge} - \text{Evapotranspiration} - \text{Pumping})$$

### 3. Smart Data Guard with Extended Kalman Filter (EKF)
A 3-layer automated data integrity system protects the village database:
1. **Layer 1 (Physical Bounding)**: Flags negative depths (artesian errors) and depths exceeding physical well bedrock ($d > d_{\text{total}}$).
2. **Layer 2 (Kinematic Velocity & EKF)**: Tracks aquifer recession rates ($v = \Delta d / \Delta t$). If a reading implies a sudden $10\text{ m/day}$ drop without pumping, it isolates decimal errors (e.g., typing $124.0\text{ m}$ instead of $12.4\text{ m}$) and suggests the true reading.
3. **Layer 3 (Pumping Drawdown Detection)**: If a volunteer records a reading while a diesel/electric submersible pump is active, the system detects localized cone-of-depression drawdowns and tags the record rather than skewing the regional water table.

### 4. Interactive "What-If" Agronomic Simulator
Translates complex hydrogeological equations into intuitive, real-time sliders for farmers and extension officers:
* **Adjustable Parameters**: Static Water Table Depth ($0–20\text{ m}$), Well Diameter ($1.0–5.0\text{ m}$), Physical Bedrock Depth ($10–25\text{ m}$), and Farm Size ($0.5–4.0\text{ ha}$ / $2–16\text{ Bighas}$).
* **Dynamic Cutaway Visualizer**: Interactive cylinder showing static water table, saturated water column, usable storage volume in Litres, and a mandatory $1.5\text{ m}$ pump suction clearance safety buffer.

### 5. Agricultural Economics & Farmer Profit Engine
Replaces guesswork with empirical agricultural economics calibrated to **ICAR (Indian Council of Agricultural Research)** crop production benchmarks and **Rajasthan Mandi Minimum Support Price (MSP)** data:
* **Cultivation Cost**: Comprehensive input tracking (seeds, basal and top-dress fertilizer, labor, and baseline irrigation energy).
* **Projected Gross Revenue**: Calculated from conservative harvest yields (Wheat: $3,500\text{ kg/ha}$; Mustard: $1,400\text{ kg/ha}$; Chickpea: $1,100\text{ kg/ha}$) multiplied by prevailing Mandi MSPs.
* **Expected Net Profit**: Net margin after subtracting all input and energy costs.
* **Pumping Lift Energy Surcharge**: When groundwater tables drop deeper than $10\text{ m}$ bgl, an energy lift penalty of $+1.5\%$ per additional meter is dynamically added to reflect increased pump kilowatt-hour consumption.
* **Drought Value-at-Risk ($VaR$) Alert**: If available water column falls below safe crop thresholds, the dashboard issues an immediate financial risk penalty warning.

### 6. Water Productivity Intelligence ($PWP$ & $EWP$)
Empowers water committees and funding agencies to quantify groundwater efficiency:
* **Physical Water Productivity ($PWP$)**: Kilograms of grain produced per cubic meter of water ($\text{kg/m}^3$). Standard benchmark: Wheat $\approx 0.78\text{ kg/m}^3$; Mustard $\approx 0.58\text{ kg/m}^3$.
* **Economic Water Productivity ($EWP$)**: Financial wealth generated per unit of water ($₹/\text{m}^3$). In normal seasons, optimal wheat-mustard mixes generate $₹11.00–₹15.00/\text{m}^3$.
* **Total Volumetric Consumption**: Displayed in both cubic meters ($\text{m}^3$) and Litres ($L$).

### 7. Peer-Reviewed Methodological Transparency
Accessible via the simulator's built-in **"Inspect Mathematical Methodology"** drawer, providing full scientific auditability for academic reviewers:
* **Crop Evapotranspiration ($ET_c$)**: Calculated via the **FAO-56 Penman-Monteith** standard:
  $$ET_c = K_c \times ET_0$$
  Calibrated for semi-arid Rajasthan: Wheat ($450\text{ mm}$ over 4–5 irrigations), Mustard ($240\text{ mm}$ over 2–3 irrigations), Chickpea ($180\text{ mm}$ drought-hardy).
* **Aquifer Mass Balance**: Computes net seasonal storage change across the watershed:
  $$\Delta V = A \times S_y \times \Delta h$$
  Calibrated to Dharta’s hard-rock crystalline gneiss/schist aquifer with specific yield $S_y = 0.025$ ($2.5\%$).

### 8. OurWater / MyWell Citizen-Science REST Bridge (Integration Blueprint)
Rather than replacing existing community tools, Smart MARVI is architected as an intelligence layer ready to plug directly into the participatory **OurWater / MyWell** ecosystem:
* **Ingest Specification (`GET /api/v1/ourwater/readings`)**: Designed to pull crowdsourced Sunday sounder measurements and manual rain gauge logs from village Bhujal Jankaars.
* **Egress Specification (`POST /api/v1/advisory/village`)**: Designed to push calibrated 60d/90d traffic-light alerts, optimal crop sowing percentages, and economic risk metrics directly into village mobile feeds and noticeboard displays.
* **Current Operational Status**: Tested and calibrated using the comprehensive **9-year historical MARVI Dharta dataset** (452 consecutive weekly measurements). The REST endpoints are fully structured and ready for live production integration once bilateral API access credentials are established under the Maitri project.

---

## 4. Where Did the Data Come From? (Ground-Truth Dataset)

The AI forecaster was trained and evaluated on an uninterrupted empirical time series from the **Dharta Watershed** (Bhinder block, Udaipur District, Rajasthan):

* **Time Span**: Nearly **9 full years** of continuous weekly hydrological records (**January 2016 to October 2024**).
* **Temporal Resolution**: Over **3,200 days** of daily weather observations synthesized into **452 consecutive weekly measurements**.
* **Zero Temporal Data Leakage**:
  * **Training Set**: February 2016 – August 2022 (339 sliding sequences).
  * **Embargo Buffer**: Mandatory 6-week quarantine gap to prevent temporal autocorrelation leakage.
  * **Out-of-Time Test Horizon**: October 2022 – October 2024 (101 unseen sequences across 2 full annual crop cycles).

### Verified Ground-Truth Data Feeds:
1. **Climate & Meteorology**: NASA POWER agroclimatology portal (solar radiation, temperature, relative humidity) and India Meteorological Department (IMD) daily precipitation records.
2. **Groundwater Fleet**: 10 monitored stations across Dharta watershed:
   * **9 Community Farmer Open Dug Wells** (Depths: $14.0–19.5\text{ m}$; diameters: $1.8–3.5\text{ m}$) monitored weekly by Bhujal Jankaars.
   * **1 CGWB Regional Benchmark Piezometer** (`Bhinder_Pz_1`, $20.0\text{ m}$ total depth) monitored by the Central Ground Water Board.

---

## 5. How Accurate Is It?

Evaluating the model on two full years of completely unseen future data (**October 2022 to October 2024**) demonstrated field-proven predictive power:

* **Overall Coefficient of Determination**: $R^2 = 0.92$ on 60-day forecasts; $R^2 = 0.86$ on 90-day forecasts.
* **60-Day Horizon Error**: Mean Absolute Error (MAE) of **only 39 cm** ($\approx 1.2\text{ feet}$).
  * *At the October Sowing Decision Gate, the error was **only 6 cm**!*
* **90-Day Horizon Error**: Mean Absolute Error (MAE) of **only 42 cm**.
* **Significance**: In hard-rock hydrogeology, predicting static water levels 2 to 3 months into the future within $40\text{ cm}$ is recognized as **globally competitive accuracy**.

---

## 6. How Can It Predict the Unseen Future?

How can the model predict water levels 90 days ahead without knowing future rainfall?

1. **Hydrological Recession in Hard Rock**:
   Post-monsoon winter rainfall in Rajasthan is near zero ($\approx 5–15\text{ mm}$ total). Under non-recharge conditions, aquifer depletion follows predictable physical exponential recession curves dictated by crystalline rock transmissivity and specific yield.
2. **8-Week Sliding Sequence Memory**:
   The model processes an 8-week sequential "movie" of the well. It captures antecedent infiltration rates, current rate of decline, temperature-driven evapotranspiration demand, and seasonal cyclicity.
3. **Strict Physical Loss Functions**:
   The AI is mathematically forbidden from simulating unprovoked water table rises during winter dry periods.
4. **Site-Specific Well Calibration**:
   The network dynamically adjusts baseline recession factors based on local topography, proximity to community check dams, and individual well bottom depth.

---

## 7. Real-Life Safety Guardrails & Operational Protocols

To ensure that village livelihoods are never jeopardized, Smart MARVI enforces three operational guardrails:

### 1. Automated Typo & Pump Drawdown Detection (EKF)
Catches volunteer transcription slips and isolates localized pumping cone-of-depression drawdowns before they enter the training pipeline or mislead advisory calculations.

### 2. Sowing Gate Lock & Hedging Protocol
* **Single October Decision Window**: Sowing choice is permanently locked in mid-October. Mid-season crop switching is biologically impossible.
* **The "Never Gamble 100%" Rule**: Even under maximum water storage, the system enforces a diversification hedge (e.g., $75\%$ Wheat + $25\%$ Mustard) to protect against unexpected dry spells.
* **Deficit Irrigation Rationing**: When weekly updates occur in November and December, the system steers *irrigation water rationing* (skipping non-critical irrigation turns) rather than unfeasible crop changes.

### 3. Emergency Drought Alarms & Value-at-Risk ($VaR$) Warnings
If 90-day forecasts project saturated water column falling below critical operational thresholds ($< 3\text{ m}$ of water remaining), the system triggers a **RED STRESS** alert, recommending immediate conservation fallowing or drought-hardy crops (Chickpea).

---

## 8. Summary Reference Matrix

| Question | Answer |
| :--- | :--- |
| **What is Smart MARVI?** | A physics-informed AI and agronomic decision portal upgrading participatory groundwater monitoring into proactive crop and economic foresight. |
| **Who developed it?** | C.R.E.A.T.E. Lab, Indian Institute of Information Technology Kottayam (IIITK), in support of the Maitri Research Initiative. |
| **What does it predict?** | Static groundwater depth 60 days and 90 days in advance, usable storage in Litres, optimal crop ratios, cultivation cost, and expected net profit. |
| **Where is the data from?** | Dharta Watershed (Udaipur District, Rajasthan); 10 stations (9 farmer wells + 1 CGWB piezometer). |
| **How much empirical data?** | Nearly 9 continuous years (Jan 2016 – Oct 2024); 452 weekly measurements; >3,200 daily climate records. |
| **How accurate is the forecast?** | $R^2 = 0.92$; 60-day MAE $= 39\text{ cm}$ (only $6\text{ cm}$ at October sowing); 90-day MAE $= 42\text{ cm}$. |
| **What makes it trustworthy?** | Governed by FAO-56 Penman-Monteith crop ET, specific yield mass conservation, Extended Kalman Filter data guard, and ICAR Mandi MSP benchmarks. |
| **Does it connect to OurWater?** | Built as a ready integration bridge with verified REST schemas (`GET /api/v1/ourwater/readings` & `POST /api/v1/advisory/village`), validated on 9 years of real MARVI field data and ready for live deployment upon partner API greenlight. |
| **Where is it deployed?** | Live and operational at **https://smart-marvi.vercel.app/**. |

---
*Smart MARVI Research Prototype • Developed by C.R.E.A.T.E. Lab, IIIT Kottayam for the Maitri Research Initiative.*
