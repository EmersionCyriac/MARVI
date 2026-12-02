# Smart MARVI AI Groundwater Forecaster & Agronomic Advisory

*(100% Zero-Synthetic Empirically Verified Architecture — Dharta / Bhinder / Udaipur Basin, Rajasthan)*

---

## 1. What This AI Does

In southern Rajasthan (Udaipur / Bhinder / Dharta hard-rock gneiss watershed), farmers face a critical cropping decision every October–November before winter (**Rabi**) sowing:

> *“Can my well safely irrigate high-value **Wheat (Gehun, ~450 mm)**, or should I shift to **Mustard (Sarson, ~240 mm)** / **Chickpea (Chana, ~180 mm)** so my well does not run dry during February flowering?”*

**Smart MARVI** evaluates genuine Government of India NWDP piezometer & dug-well observations alongside satellite climate/Earth Observation drivers to forecast groundwater depths at the critical **60-day (December/January establishment)** and **90-day / End-of-Rabi (February flowering & May pre-monsoon)** gates, converting water depth directly into **Usable Water Storage (Litres)**, **Safe Crop Allocation (%)**, and **Net Farm Income (₹)**.

---

## 2. Traditional MARVI vs. Smart MARVI (Real-Data Upgrade)

| Feature | Traditional MARVI | Upgraded Zero-Synthetic Smart MARVI |
| :--- | :--- | :--- |
| **Foresight** | Reactive manual logs showing past depth only. | **Dual-Horizon & Seasonal Forecaster + P10–P90 Bands**: Verified **60d / 90d** and **Nov→May Rabi** predictions (`Model 1`: unseen `R² = 0.8928 / 0.7831`; `Model 2`: unseen `R² = 0.7612`). |
| **Telemetry Source** | Paper registers / disconnected phone entries. | **18 Verified GoI NWDP Stations**: 6 automated 6-hourly DWLR piezometers (through `2026-11-29`) + 12 Rajasthan GWD manual open dug wells (`2011–2023`). |
| **Climate & Earth Obs.** | Local rain gauge estimates only. | **ECMWF ERA5-Land** (`2015–2026-11-29` ET₀ + soil moisture), **NASA POWER** (`2001–2026`), **Rajasthan SW Gauges**, **Copernicus DEM GLO-30 (30 m)** & **342 Dynamic World V1 (10 m)** scenes. |
| **Data Quality Guard** | Typo-prone (10x decimal slips, active pump drawdown). | **Smart Data Guard (EKF)**: 3-layer Physical Boundary + Extended Kalman Filter (`velocity`, `Z-score`) + 2 km Spatial Neighborhood validator. |
| **Crop & Financial Decision** | Generic heuristic advice. | **Agronomic What-If Simulator + ICAR/MSP Economics**: Live water volume in Litres (`1.5 m` pump suction safety cushion), cost, gross revenue, net profit, pumping lift penalty, `PWP` & `EWP`. |
| **OurWater Bridge** | Disconnected logs. | **Working REST Endpoints**: Live `GET /api/v1/ourwater/readings`, `POST /api/v1/advisory/village`, `GET /api/metrics`, `GET /api/provenance`. |

---

## 3. Verified Real-Data Assets & Cryptographic Provenance

Zero synthetic data generators remain anywhere in data loading, training, inference, API responses, or UI fallbacks. Every pipeline input is checksum-verified in [`data/marvi_real_provenance.json`](data/marvi_real_provenance.json) across **16 verified raw archives**:

1. **Automated 6-Hourly DWLR Telemetry (2021–2026-11-29)**: Central Ground Water Board (`CGWB`) & Rajasthan Ground Water Department (`GWD`) 6-hourly piezometer series aggregated by Sunday median (`1,560` weekly DWLR–climate rows across `7` stations: `RJGW_7948 Bhatewer/Dharta`, `Bhinder_Pz_1`, `Gadoli_1`, `RJGW_8214 Mavli`, `RJGW_8145 Kurabad`, `RJGW_7916 Badgaon`, `RJGW_8097 Kherwara`).
2. **Village Open Dug Well Rabi Archive (2011–2023)**: `sgwd_man_m_rj_11_24.csv` providing `1,040` real `Nov → May` paired seasonal drawdown trajectories across **92 villages** in Bhinder / Mavli / Kurabad / Badgaon / Girwa blocks.
3. **30-Year Regional CGWB Benchmark (1994–2024)**: `942` paired `Nov → Jan` (~60-day) quarterly observations across **63 Udaipur-region stations**.
4. **Meteorology & Soil Hydrology**: Daily Rajasthan SW manual rain gauges (`Vallabhnagar 821.5 mm`, `Mavli 991.7 mm`, `Badgaon 731.3 mm`, `Udaipur Girwa 894.9 mm`), **ECMWF ERA5-Land** daily rainfall, `ET₀`, and layer soil moisture (`0–7 cm`, `7–28 cm`) through `2026-11-29`, and **NASA POWER** (`2001-01-01..2026-11-26`).
5. **Satellite Terrain & Land Cover (GEE Project `mazha-516407`)**: **Copernicus DEM GLO-30 (30 m)** elevation/slope + **Google Dynamic World V1 (`10 m`, `342` scenes `2025-11-01..2026-12-01`)** over all station footprints.

---

## 4. Three Zero-Leakage Trained Models & Unseen Test Results

All scalers, Ridge regressors, PyTorch `MARVILSTM` normalization stats, and pre-test station hydraulic amplitudes are fitted **strictly inside the chronological training split** with **zero test leakage**:

| Model & Evaluation Scope | Split & Purge Policy | Unseen Test Accuracy (`R²`) | `RMSE` | `MAE` |
| :--- | :--- | :---: | :---: | :---: |
| **Model 1 — 60-Day DWLR Forecaster** (`Physics-Informed MARVILSTM + Ridge + HistGBR`) | Train `≤ 2024-09-29` (`n = 828`), **14-week purge embargo**, Unseen test `2025-01..2026-09` (`n = 304`) | **$0.8928$** | $1.209\text{ m}$ | $0.935\text{ m}$ *(Bhatewer: $0.45\text{ m}$)* |
| **Model 1 — 90-Day DWLR Forecaster** (`Physics-Informed MARVILSTM + Ridge + HistGBR`) | Same strict chronological test (`2025-01..2026-09`, `n = 304`) | **$0.7831$** | $1.707\text{ m}$ | $1.307\text{ m}$ *(Bhatewer: $0.55\text{ m}$)* |
| **Model 2 — Open Dug Well Rabi (`Nov → May`)** (`92` Udaipur/Bhinder villages) | Train `2011–2018` (`n = 691`), Unseen test `2019–2023` (`n = 349`) | **$0.7612$** | $2.98\text{ m}$ | $2.04\text{ m}$ |
| **Model 3 — 30-Yr CGWB `Nov → Jan` (~60d Gate)** (`63` CGWB stations) | Train `1994–2016` (`n = 760`), Unseen test `2017–2023` (`n = 182`) | **$0.6870$** | $2.65\text{ m}$ | $1.82\text{ m}$ |

---

## 5. Traffic-Light Aquifer Classification & Crop Allocation Across 18 Verified Stations

Every station's status is evaluated by `AgronomicAdvisor` against remaining water column above bedrock ($h_{\text{col}} = D_{\text{total}} - D_{\text{critical}}$), excluding a mandatory $h_{\text{buffer}} = 1.5\text{ m}$ pump suction safety cushion:

| Status | Remaining 90d Water Column ($h_{\text{col}}$) | Verified Stations (`18` Total) | Recommended Rabi Mix | Guidance |
| :---: | :---: | :---: | :---: | :--- |
| **GREEN (Safe)** | $\ge 4.5\text{ m}$ | **16 Stations** (`Bhatewer PZ & DW`, `Rundera`, `Menar`, `Mavli Dangiyan`, `Modi`, `Nawaniya`, `Neemri`, `Puriya Kheri`, `Vallabhnagar`, `Bhinder DW & PZ`, `Gadoli`, `Mavli`, `Kurabad`, `Badgaon`) | **75% Wheat + 25% Mustard** | Strong 90d aquifer storage; full irrigation feasible with 25% mustard risk hedge. |
| **AMBER (Alert)** | $2.5\text{ m} \le h_{\text{col}} < 4.5\text{ m}$ | **2 Stations** (`RJGW_7963 Lalpura`: $3.88\text{ m}$; `RJGW_WARNI Warni`: $4.45\text{ m}$) | **80% Mustard + 20% Chickpea** | Eliminates wheat flowering dry-out risk (`₹0` wheat crop loss). |
| **RED (Critical Gate)** | $< 2.5\text{ m}$ | *(Triggered live in Simulator / Guard `< 2.5 m` scenarios)* | **50% Chickpea + 50% Fallow** | Protects pump & village drinking water (`₹17,000` net return on 1 ha vs unhedged crop failure). |

---

## 6. Named Equations, Smart Data Guard & Live REST API

* **Hydrological & Farm Economic Equations (`marvi_advisory/advisor.py`, verified by `22/22` pytest checks):**
  * **Hydraulic Column & Storage Equation:** $h_{\text{col}} = \max(0, D_{\text{total}} - D_{90\text{d}})$, excluding mandatory $1.5\text{ m}$ pump buffer for $V_{\text{usable}} = \pi r^2 \max(0, h_{\text{col}} - 1.5)$.
  * **Rabi Aquifer Recuperation Turnover Ratio:** $q_{\text{daily}} = V_{\text{seasonal}} / 120\text{ d}$ and $N_{\text{cycles}} = V_{\text{seasonal}} / V_{\text{usable}}$, reconciling snapshot dug-well Litres with seasonal crop water budgets.
  * **Seasonal Lift & Pumping Surcharge Equation:** $D_{\text{eff}} = (D_{\text{now}} + D_{90\text{d}}) / 2$; deeper than $10\text{ m}$ adds $C_{\text{pump}} = C_{\text{base}} \times (D_{\text{eff}} - 10) \times 0.025$.
  * **Physical & Economic Water Productivity (`PWP`, `EWP`):** $\text{PWP} = \text{Yield (kg)} / V_{\text{seasonal}}\text{ (m}^3\text{)}$ and $\text{EWP} = \text{Net Profit (₹)} / V_{\text{seasonal}}\text{ (m}^3\text{)}$ (e.g., Wheat `₹10.22/m³` vs. Mustard `₹16.67/m³` vs. Chickpea `₹18.89/m³`).
  * **Unhedged Drought Value-at-Risk (`VaR`):** `35%` (`AMBER`) or `75%` (`RED`) of Wheat input exposure on full farm bighas.
* **Smart Data Guard (`marvi_guard/`) & EKF Mahalanobis Z-Score:** $Z_{\text{EKF}} = |d_{\text{obs}} - d_{\text{pred}}| / \sqrt{P_{00} + R}$. Layer 1 validates physical bounds & 10× decimal slips (`124.0 m -> 12.4 m`); Layer 2 enforces active pump drawdown flags even across cold-trail gaps (`> 45` days) alongside Z-score anomalies; Layer 3 cross-checks Haversine neighbors within `2 km`.
* **Implemented REST Endpoints & OurWater Rejection Interlock:**
  * `GET /api/wells` & `GET /api/forecast?well_id=...` — Verified `18`-station inventory & 60d/90d trajectories.
  * `GET /api/metrics` & `GET /api/provenance` — Full zero-leakage scores & SHA-256 manifest (`16` raw archives).
  * `POST /api/advisory` & `POST /api/guard/validate` — Interactive Agronomic Simulator (`EconomicMetrics` + `per_crop_breakdown`) & EKF Validator.
  * `GET /api/v1/ourwater/readings` & `POST /api/v1/advisory/village` — Two-way OurWater REST integration; hard-rejected unphysical inputs withhold farm advice (`advisory_withheld: true`) rather than computing crop returns on invalid depths.

---

## 7. Real-Data Acquisition & Impact of MARVI Team Data / Adoption

### How Smart MARVI Fetches Real Data
1. **Automated Government & Satellite Feeds (`marvi_pipeline/`):**
   * `marvi_pipeline/nwdp_fetcher.py`: Streams GoI NWDP CGWB 6-hourly piezometer CSVs and IMD rainfall directly from `nwdp.nwic.gov.in`.
   * `marvi_pipeline/weather_fetcher.py`: Downloads daily climate parameters via `power.larc.nasa.gov/api/temporal/daily/point` (NASA POWER) alongside ECMWF ERA5-Land precipitation, `ET₀`, and `0–28 cm` soil moisture (`era5_dharta_2015_2026.json`).
   * `marvi_pipeline/ingest_real_marvi.py`: Compiles NWDP telemetry, Rajasthan GWD manual dug-well records (`sgwd_man_m_rj_11_24.csv`), Copernicus DEM (`30 m`), and Google Dynamic World V1 (`10 m`), recording SHA-256 checksums in `data/marvi_real_provenance.json` before `train_model.py` retrains `MARVILSTM + Ridge + HistGBR`.
2. **MARVI Field Data Onboarding (OurWater / *Bhujal Jankaar* CSVs):**
   * **Bulk CSV History:** Exported MARVI/MyWell logs (`well_id`, `date`, `depth_to_water_m`, `total_depth_m`, `diameter_m`, `lat`, `lon`) drop into `ingest_real_marvi.py` for full station-specific retraining.
   * **Live Field Sync:** OurWater / Kobo apps post single measurements (`{well_id, depth_m, is_pumping, date, measured_by, area_ha}`) to `POST /api/v1/advisory/village`.

### What Changes When the MARVI Team Shares Data or Uses This System
1. **Open Dug Wells Gain True Jan/Feb Verification:** Weekly/fortnightly *Bhujal Jankaar* readings replace `Nov/May` 6-month blind spots with real January (`60d`) and February (`90d`) comparison lines.
2. **Tighter Uncertainty Envelopes (`±2–3 m → ~0.4–0.9 m`):** Continuous winter observations allow `Model 1` weekly momentum features (`gwl_delta_1wk`, `gwl_delta_4wk`) to narrow P10–P90 bands dynamically.
3. **Dense Local Network (`18` Reference Stations → `100s` of Farmer Wells):** Exact well diameters and dense `< 2 km` neighbors activate `SpatialNeighborhoodRule` (`WARN_SPATIAL_OUTLIER`) across entire villages and stop stale `>45`-day cold-trail resets.
4. **Village-Specific Physics & Economics:** Retraining calibrates local hard-rock recuperation rates (`q_daily`), customized ICAR crop yields/costs, and proactive October sowing hedges (`75/25` Wheat/Mustard or `80/20` Mustard/Chickpea) plus mid-winter pump protection.

---
*Smart MARVI Research Prototype • C.R.E.A.T.E. Lab, IIIT Kottayam (Maitri Research Initiative)*
