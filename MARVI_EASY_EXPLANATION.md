# Smart MARVI — Easy Stakeholder Overview

**Zero-Synthetic Real-Data Edition (`18` Verified GoI NWDP Stations across Dharta, Bhinder, Mavli, Vallabhnagar, Kurabad & Badgaon)**

---

## Quick Comparison

| Capability | Traditional MARVI | Upgraded Zero-Synthetic Smart MARVI |
| :--- | :--- | :--- |
| **Planning Horizon** | Past depth logs only | **60-Day / 90-Day & Nov→May Rabi Forecasts + P10–P90 Cones** (`Model 1`: unseen `R² = 0.8928 / 0.7831`; `Model 2`: unseen `R² = 0.7612`). |
| **Verified Observations** | Manual paper sheets | **6** 6-hourly GoI DWLR Piezometers (`2021–2026`) + **12** Rajasthan GWD Open Dug Wells + **92** regional Rabi villages (`2011–2023`). |
| **Satellite & Weather** | Manual rain gauge only | **ECMWF ERA5-Land** (`ET0`, soil moisture through `2026-11-29`), **NASA POWER** (`2001–2026`), **Copernicus 30 m DEM**, **342 Dynamic World V1** scenes. |
| **Quality Filtering** | Unchecked typos & active pump bias | **Smart Data Guard (EKF)**: Catches 10× decimal typos (`124 m -> 12.4 m`), negative bounds, and active pumping cones. |
| **Crop & Money Advice** | Rule of thumb | **Interactive Simulator**: Calculates usable **Litres** (`1.5 m` pump cushion), **Wheat/Mustard/Chickpea/Fallow (%)**, Net Profit (`₹`), and `EWP (₹/m³)`. |
| **OurWater REST APIs** | Separate spreadsheets | Working `GET /api/v1/ourwater/readings` and `POST /api/v1/advisory/village` JSON endpoints. |

---

## What the Verified Basin Shows Today (`18` Stations)

* **16 GREEN (Safe)**: Bhatewer (DW & PZ), Rundera, Menar, Mavli Dangiyan, Modi, Nawaniya, Neemri, Puriya Kheri, Vallabhnagar, Bhinder (DW & PZ), Gadoli, Mavli, Kurabad, Badgaon → **75% Wheat + 25% Mustard**.
* **2 AMBER (Alert)**: **Lalpura** (`3.88 m` 90d col) and **Warni** (`4.24 m` 90d col) in Bhinder Block → **80% Mustard + 20% Chickpea** (avoids Wheat crop failure).
