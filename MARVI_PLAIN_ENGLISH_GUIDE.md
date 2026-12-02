# Smart MARVI — Complete Plain-English Guide

**Everything about Smart MARVI explained simply for new readers, village coordinators, hydrologists, and project reviewers.**
*(Updated Local Real-Data Edition — Zero Synthetic or Made-Up Numbers)*

---

## 1. The Simple Story: Why Does Smart MARVI Exist?

Every October–November, right after the monsoon rains end, farmers in southern Rajasthan (**Dharta, Bhinder, Vallabhnagar, Mavli, Kurabad, and Badgaon** in Udaipur District) have to make one of the toughest money decisions of their year before planting winter (**Rabi**) crops:

* **Wheat (*Gehun*):** Pays high harvest income, **but needs 4–5 heavy irrigations (`~450 mm` of water)**.
* **Mustard (*Sarson*):** Pays good income, **but needs only 2–3 irrigations (`~240 mm`)**.
* **Chickpea (*Chana*):** Survives dry winters well (**`~180 mm`**).
* **Fallow / Fodder:** Leaves part of the land unplanted so underground water stays safe for cattle and village drinking wells.

**The Trap:** Sowing is locked once in mid-October/November. If a farmer plants Wheat assuming the well has plenty of water, and the well runs dry by January or February when the Wheat flowers, **the entire crop dies and all seed, fertilizer, and diesel money is lost.**

**Smart MARVI solves this before a single seed is planted.** It reads real Government of India well measurements, weather satellites, and soil moisture records to predict **60 days ahead (December/January)** and **90 days ahead (February flowering stage)**—and turns depth in meters directly into **usable Litres**, **safe crop mixes (%)**, and **expected net profit in Rupees (`₹`)**.

---

## 2. Old MARVI vs. New Zero-Synthetic Smart MARVI

| What Changed | Original MARVI | New Smart MARVI (Real-Data Upgrade) |
| :--- | :--- | :--- |
| **Direction of View** | Looked backward at paper logbooks ("what happened last month"). | Looks **60 & 90 days forward** to guide crop choice before sowing. |
| **Data Source** | Unchecked manual notes / older placeholder demo numbers. | **100% Real Government & Satellite Records:** 18 verified CGWB & Rajasthan GWD stations, 92 village well histories, ECMWF ERA5-Land, NASA weather, Copernicus 3D elevation, and 342 Sentinel-2 Dynamic World satellite scenes. |
| **Mistake Filtering** | Typos (like `124 m` instead of `12.4 m`) and active pump readings distorted logs. | **Smart Data Guard:** Automatically rejects impossible readings, suggests `10×` decimal typo fixes, and flags running pumps. |
| **Crop & Money Advice** | Depth in meters (`m bgl`) only. | Shows **usable Litres**, **safe Wheat / Mustard / Chickpea %**, **Net Profit (`₹`)**, extra **pumping electricity/diesel costs**, and **Rupees earned per `1,000 L` (`m³`)**. |
| **OurWater Phone App** | Disconnected records. | Working two-way **REST APIs** (`GET` volunteer logs, `POST` live verified village advice). |

---

## 3. Understanding the Two Types of Wells (Crucial for Reading Charts!)

On the **Map** and **AI Forecaster** tabs, there are **18 real monitoring stations** grouped into **two very different types**:

### Type A: `6` Automated 24/7 Sensors (*"6-Hourly DWLR Piezometers"*)
* **Stations:** `RJGW_7948` (Bhatewer North), `Bhinder_Pz_1`, `Gadoli_1`, `RJGW_8214` (Mavli), `RJGW_8145` (Kurabad), `RJGW_7916` (Badgaon).
* **How they work:** Electronic probes sit underground and measure water depth **every 6 hours automatically** (`2021–Nov 2026`).
* **What their chart shows:** Because a real sensor measured the well every week through January (`60d`) and February (`90d`), the chart plots **two real comparison lines**:
  * **Black solid line:** What the actual sensor really measured 60 or 90 days later.
  * **Blue / Purple dashed line:** What our AI predicted **back before those 60 or 90 days happened** (using zero future information).
  * *Accuracy check:* Across unseen `2025–2026` test weeks, the 60-day AI hits `R² = 0.8928` (`0.45 m` average error at Bhatewer) and 90-day AI hits `R² = 0.7831` (`0.31–0.55 m` at Bhatewer).

### Type B: `12` Village Open Dug Wells (*"Bi-Annual Village Dug Wells"*)
* **Stations:** Bhatewer Core, Rundera, Menar, Mavli Dangiyan, Modi, Nawaniya, Neemri, Puriya Kheri, Warni, Vallabhnagar, Lalpura, Bhinder.
* **How they are measured:** In official Rajasthan GWD records (`16,368` rows), officers visit farmer open wells **only twice a year**: once around **November 10** (right after monsoon) and once around **May 30** (peak summer). There are **zero** readings in January or February.
* **What their chart shows (strictly 60 & 90 days):**
  * **Black line (`Observed Nov`):** Actual November post-monsoon starting water depth.
  * **Blue dashed line (`60-Day AI Forecast`):** Where the water is projected to sink by **January**.
  * **Purple line (`90-Day AI Forecast`):** Where the water is projected to sink by **February**.
  * **Why is there NO "Actual 90d" black line on Open Dug Wells?** Because nobody visited those village wells in February! Rather than inventing fake "Actual" dots between November and May, the system honestly notes *"Nov/May only (No Jan/Feb obs)"*.

---

## 4. Three Things That Often Surprise New Readers on Charts (Explained Simply)

### Surprise 1: Why does the vertical axis have `0` at the TOP and `20` at the BOTTOM?
Because groundwater is measured as **depth below ground (`meters bgl`)**:
* **`2 m`** = water is **close to the surface** (lots of water in the well → sits **high** on the chart).
* **`18 m`** = water has sunk **deep underground** (low water left → sits **low** on the chart).
Inverting the axis makes the chart match physical reality: when water fills up, the line goes **UP**; when water drops, the line goes **DOWN**.

### Surprise 2: Why is there a big gap between the Black (`Nov`) line and Purple (`90d`) line on wells like Modi (`RJGW_7972`)?
That gap is **not a mistake** — it is **3 months of real water dropping underground**!
* Southern Rajasthan lies on **hard fractured granite/gneiss rock**. Unlike loose sand sponges, hard rock holds small amounts of water per meter of rock depth.
* Once winter irrigation pumping begins in November, open dug wells like **Modi** (`31.5 m` deep) regularly drop **`10 to 16 meters`** over the dry season (`e.g., 5.25 m in Nov → 15.20 m in May`). So seeing a **`~4.7 m` drop by 90 days (`8.45 m → 13.17 m`)** is completely real for fractured hard rock.
* Also note: clicking any label in the chart legend toggles that line off/on (putting a strikethrough across hidden lines like `60-Day Forecast`). Clicking it again restores it!

### Surprise 3: Why is there a soft purple shaded ribbon (`80% Confidence Cone`), and why is it wider on Dug Wells?
Think of the shaded band as honest **real-world weather and pumping wiggle room** calibrated from past winters:
* Between November and February, two things can swing water levels without warning: **how often neighbors pump** and **surprise winter rain vs dry heat** (for example, `Spring 2022` had just **`8 mm`** rain while `Spring 2023` received **`100 mm`** of unseasonal storms).
* On **Bi-Annual Open Dug Wells** (no weekly readings between Nov and Feb), past data shows roughly **`±2 to 3 m`** of winter uncertainty—so the band spreads wider honestly. *(You can uncheck **"Show 80% Climate Confidence Band"** right above the chart anytime for a cleaner single-line view.)*
* On **Automated 6-Hourly Sensors** (which watch water every day up to today), recent trends narrow the uncertainty much tighter (**`0.3–0.6 m`** at Bhatewer).

---

## 5. Walking Through All 4 Tabs in the App

### Tab 1: Watershed Map (`18` Real Stations)
Every pulsing pin represents a verified GoI NWDP station at its **exact real village GPS location**, colored by its predicted **90-Day Water Column** (water height remaining above the well bottom):
* **🟢 GREEN (`16` stations, `≥ 4.5 m` water left at 90 days):** Safe storage → Recommends **75% Wheat + 25% Mustard** *(never 100% Wheat — always keep a 25% low-water Mustard hedge!)*.
* **🟡 AMBER (`2` stations — `Warni` `4.45 m` & `Lalpura` `3.88 m` left):** Tight reserve (`2.5–4.5 m`) → **No Wheat!** Recommends **80% Mustard + 20% Chickpea**.
* **🔴 RED (`< 2.5 m` water left):** Critical danger of pump running dry → Recommends **50% Chickpea + 50% Fallow** to protect village drinking water. *(Test live anytime inside the Agronomic Simulator by choosing "Drought Stress" or dragging water depth deeper!)*

### Tab 2: AI Forecaster
1. Filter stations with one click: **`All Verified (18)`**, **`6-Hourly Automated Sensors (6)`**, or **`Bi-Annual Village Dug Wells (12)`**.
2. Switch views: **`60-Day Horizon`**, **`90-Day Horizon`**, or **`Dual View (Comparison)`**.
3. Toggle the **`80% Climate Confidence Band`** box to inspect risk bounds.

### Tab 3: Crop Planning & What-If Simulator
Move sliders for **Current Water Depth**, **Well Width (Diameter)**, **Total Well Depth**, and **Farm Size (`1 hectare = 4 Bighas`)**, or load any real monitored well to calculate instantly:
* **Usable Litres:** Excludes the mandatory **`1.5 m` bottom pump buffer** (pumps cannot suck the very bottom mud/air).
* **Safe Crop Bars:** Wheat / Mustard / Chickpea / Fallow mix.
* **ICAR Farm Economics:** Cultivation cost (`seeds, fertilizer, labor`), Harvest revenue at MSP benchmarks, Net Farmer Profit (`₹`), extra **pumping electricity/diesel surcharge below `10 m` depth**, grain grown per `1,000 L` (**Physical Water Productivity**), and Rupees earned per `1,000 L` (**Economic Water Productivity**).

### Tab 4: Smart Data Guard (Mistake Catcher) & OurWater Bridge
* Test how Smart Data Guard inspects volunteer measurements through **3 layers**:
  1. **Physical Bounds:** Rejects negative values or readings deeper than the well bottom, while catching **`10×` typing slips** (`124.0 m → suggests 12.4 m`).
  2. **Pump & Speed Check (EKF):** Flags measurements taken while an irrigation motor pump is running (temporary suction cone around the pipe).
  3. **Neighbor Check:** Cross-checks nearby stations within `2 km`.
* Click **OurWater Platform Integration Bridge** → **"Test Live OurWater Endpoints"** to see `GET /api/v1/ourwater/readings` and `POST /api/v1/advisory/village` return live verified JSON.

---

## 6. Every Calculation Behind the Advice (Named Equations Explained Simply)

1. **Hydraulic Water Column & Cylinder Storage Equations (`h_col`, `V_usable`)**
   * `h_col = max(0, Total Well Depth − 90-Day Predicted Depth)`
   * `V_usable = π × r² × max(0, h_col − 1.5 m) × 1,000 Litres`
   * Excludes a mandatory `1.5 m` bottom pump buffer so motors never suck air or mud. Traffic-light thresholds check `h_col`: **GREEN (`≥ 4.5 m`)**, **AMBER (`2.5–4.5 m`)**, **RED (`< 2.5 m`)**.
2. **Rabi Aquifer Recuperation Turnover Ratio (`q_daily`, `N_cycles`)**
   * `q_daily = Seasonal Water Consumed (m³) / 120 days` | `N_cycles = V_seasonal / V_usable`
   * Reconciles a dug well's single-moment Litre capacity with a whole winter crop (`1 ha` of `75% Wheat + 25% Mustard` uses `3,975 m³`, i.e., `33.1 m³/day` lateral rock recharge vs. `19.0 m³/day` on `80% Mustard + 20% Chickpea`).
3. **Effective Seasonal Lift & Pumping Surcharge Equations (`D_eff`, `C_pump`)**
   * `D_eff = (Depth Now + 90-Day Depth) / 2` | `C_pump = Base Cost × max(0, (D_eff − 10.0 m) × 2.5%)`
   * Accounts for extra electricity/diesel when winter drawdown drops seasonal lift deeper than `10 m`: e.g. **Bhatewer DW (`5.89 m` lift) → `₹0` surcharge**, **Puriya Kheri (`10.88 m` lift) → `+₹561`**, **Warni (`17.48 m` lift) → `+₹3,216`**.
4. **ICAR Net Farm Profit & Drought Value-at-Risk Equations (`Profit_net`, `VaR`)**
   * `Profit_net (₹) = Gross Revenue − (Input Cost + C_pump)` (`Wheat ₹7,000/18,500`, `Mustard ₹4,500/14,500`, `Chickpea ₹3,500/12,000` per Bigha).
   * `VaR = 35%` (`AMBER`) or `75%` (`RED`) of Wheat input exposure (`₹28,000/ha`).
5. **Physical & Economic Water Productivity Equations (`PWP`, `EWP`)**
   * `PWP = Total Yield (kg) / Water Consumed (m³)` | `EWP = Net Profit (₹) / Water Consumed (m³)`
   * Shows why shifting away from thirsty Wheat boosts value per drop: **Wheat (`₹10.22/m³`) → Mustard (`₹16.67/m³`) → Chickpea (`₹18.89/m³`)** (e.g., `Puriya Kheri GREEN ₹11.05/m³` vs `Warni AMBER ₹15.61/m³`).
6. **Smart Data Guard Equations (`10× Typo`, `EKF Mahalanobis Z-Score`, `OurWater Safety Interlock`)**
   * `Z_EKF = |Observed − Predicted| / √(P₀₀ + R)` plus `2 km` Haversine neighbor median cross-check.
   * Flags running pumps even across cold-trail measurement gaps (`> 45` days) and withholds `POST /api/v1/advisory/village` crop guidance (`advisory_withheld: true`) if unphysical inputs are rejected.

---

## 7. How We Fetch Real Data — & What Changes If the MARVI Team Shares Data or Uses This

### How Smart MARVI Gets Real Data
1. **Public Government & Satellite Portals (Already Built-In):**
   * `marvi_pipeline/nwdp_fetcher.py` fetches official Government of India NWDP / CGWB 6-hourly piezometer records and rainfall files from `nwdp.nwic.gov.in`.
   * `marvi_pipeline/weather_fetcher.py` pulls daily rainfall, temperature, and solar radiation from NASA POWER (`power.larc.nasa.gov`) plus European ERA5-Land soil moisture and evaporation (`ET₀`).
   * `marvi_pipeline/ingest_real_marvi.py` combines these with Rajasthan GWD village dug-well archives (`sgwd_man_m_rj_11_24.csv`), `30 m` terrain elevation, and Sentinel-2 satellite crop maps—verifying every file with SHA-256 hashes before `train_model.py` trains the AI.
2. **MARVI Team & *Bhujal Jankaar* (BJ) Field Data (Two Easy Paths):**
   * **Historical Register / Spreadsheet Export (CSV):** MARVI's existing MyWell/village logs (well location, `total_depth_m`, well width, `date`, depth reading) load straight into the ingestion script to retrain the AI on actual farmer wells.
   * **Weekly Live Field Sync:** Village volunteers or the OurWater phone app send new measurements directly to `POST /api/v1/advisory/village` to get instant validation and crop advice.

### What Changes Immediately When the MARVI Team Shares Data or Uses Smart MARVI
| Area | Today (`18` GoI Reference Wells Only) | After MARVI Shares Weekly BJ Data & Uses the App |
| :--- | :--- | :--- |
| **Jan/Feb Chart Lines** | Bi-annual dug wells only have `Nov` & `May` official visits—so there is no actual Jan/Feb line. | Weekly/fortnightly BJ readings fill winter dates, showing real **Observed vs. AI (`60d` & `90d`)** on village dug wells too! |
| **Forecast Precision (`P10–P90`)** | Without weekly winter readings, dug-well confidence cones spread `±2–3 m` for weather uncertainty. | Weekly water-level momentum shrinks uncertainty sharply toward sensor accuracy (**`~0.4–0.9 m`**). |
| **Number of Farm Wells** | `18` verified district reference wells/sensors. | Scales cleanly to **hundreds of exact farmer wells** with known diameters and **`< 2 km` neighbor cross-checks** active everywhere. |
| **Village Decisions & Pumps** | Uses regional ICAR averages and Nov/May EKF resets (`>45` days apart). | Weekly EKF flags running pumps and typos in real time; farmers lock safe Oct crop mixes & stop pumping before motors run dry. |

---

## 8. Frequently Asked Questions (Plain-English Q&A)

* **Q: Is any part of the new dashboard fake or made-up?**
  **A: No.** Every synthetic generator and fake volunteer well was deleted. All `16` official datasets carry SHA-256 verification checksums in `/api/provenance`, and models are tested strictly on unseen future years (`6-hourly 60d R² = 0.8928`, `90d R² = 0.7831`; `92-village Rabi R² = 0.7612`).

* **Q: Why can't automated AI get 100% accuracy 3 months ahead?**
  **A:** Real groundwater 90 days ahead depends on unexpected heatwaves, unseasonal rainstorms, and neighboring farmers turning irrigation pumps on or off. Having `~0.3–1.3 m` real-world accuracy plus an honest confidence cone gives villagers far safer advice than fake smoothed lines.

* **Q: What happens when a well shows AMBER (like Warni or Lalpura) or RED?**
  **A:** **AMBER (`2.5–4.5 m` water column left at 90 days)** advises **Zero Wheat** and shifts acreage to **80% Mustard + 20% Chickpea**, cutting water demand roughly in half. **RED (`< 2.5 m` left)** triggers drought protection (**50% Chickpea + 50% Fallow**) to keep drinking wells and cattle water safe.

* **Q: Why does Smart MARVI never recommend 100% Wheat even on safe GREEN wells?**
  **A:** Even with `≥ 4.5 m` water remaining (`GREEN`), planting 100% Wheat across a village creates heavy synchronized pumping that can crash hard-rock aquifers if spring heat arrives early. Locking **75% Wheat + 25% Mustard** builds automatic drought insurance before seeds are bought.

* **Q: Why does the Simulator lock out the bottom `1.5 m` of water in every well?**
  **A:** That `1.5 m` is a mandatory **pump suction safety cushion** (*dead storage*). Pumping down to the very bottom stirs up mud and air, damages motor pumps, and risks drying out shared village drinking supplies.

* **Q: Why does farming profit drop faster when average winter water depth falls below `10 m`?**
  **A:** Lifting water from deeper than `10 m` seasonal mean lift (`D_eff`) requires more electricity or diesel hours per irrigation (`+2.5%` added cultivation cost per extra meter below `10 m` via the **Pumping Surcharge Equation**).

* **Q: What happens if a Bhujal Jankaar (village volunteer) types a mistake into the app?**
  **A:** **Smart Data Guard** screens every entry across 3 layers: it catches `10×` typing slips (`124 m → suggests 12.4 m`), rejects negative or deeper-than-well-bottom numbers, flags running pumps even on sparse long-gap wells, and checks `2 km` neighbors.

* **Q: Can mobile apps like OurWater connect safely to Smart MARVI?**
  **A:** **Yes.** Live REST endpoints allow apps to fetch verified field logs (`GET /api/v1/ourwater/readings`) and submit readings (`POST /api/v1/advisory/village`) for guard checks, 60d/90d depth forecasts, safe crop mixes, Net Profit (`₹`), and EWP/PWP—withholding advice on rejected unphysical inputs.
