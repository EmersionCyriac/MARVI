# Smart MARVI — Technical System Briefing

## 1. Zero-Synthetic Empirical Architecture

Smart MARVI replaces synthetic climate/well generators with a cryptographically hashed ingestion pipeline (`marvi_pipeline/ingest_real_marvi.py`, SHA-256 manifest in `data/marvi_real_provenance.json`) built over **16 verified GoI NWDP, ECMWF ERA5-Land, NASA POWER, Copernicus DEM, and Google Dynamic World V1 datasets**.

## 2. Models & Unseen Test Performance (`Zero Test Leakage`)

1. **Model 1 (`MARVILSTM + Ridge + HistGBR` 3-Way Twin)**:
   * Features (`20` sequential + `28` tabular window features): weekly smoothed GWL, 1w/4w/12w deltas, normalized train-baseline depth (`z_depth`), cumulative `Rain - ET0` water balance (`r_net_12w`), GEE terrain/land cover (`elev_m`, `dw_crops_pct`), 8-week means & volatility, and cyclical day-of-year encodings.
   * Chronological split: Train `<= 2024-09-29` (`n = 828`, internal chronological early-stop & conformal calibration inside train only), **14-week purge embargo**, Unseen Test `2025-01-05 .. 2026-09-06` (`n = 304`).
   * **60-Day Test**: `R² = 0.8928`, `RMSE = 1.209 m`, `MAE = 0.935 m` (`RJGW_7948` Bhatewer MAE `0.45 m`).
   * **90-Day Test**: `R² = 0.7831`, `RMSE = 1.707 m`, `MAE = 1.307 m` (`RJGW_7948` Bhatewer MAE `0.55 m`).
2. **Model 2 (`92`-Village Open Dug Well Rabi Drawdown Forecaster `Nov -> May`)**:
   * Train `2011–2018` (`n = 691`), Unseen Test `2019–2023` (`n = 349`), predicting seasonal drawdown directly using `post_wl_m`, `well_depth_m`, `monsoon_rain_mm`, `sep_oct_rain_mm`, `fill_ratio`, `prev_may_wl_m`, and strictly pre-2019 station hydraulic amplitude (`hist_amp_m`, `hist_med_m`).
   * **Unseen Test**: `R² = 0.7612`, `RMSE = 2.98 m`, `MAE = 2.04 m`.
3. **Model 3 (`30`-Year CGWB Quarterly `Nov -> Jan` ~60d Regional Benchmark)**:
   * Train `1994–2016` (`n = 760`), Unseen Test `2017–2023` (`n = 182`, `63` CGWB stations).
   * **Unseen Test**: `R² = 0.6870`, `RMSE = 2.65 m`, `MAE = 1.82 m`.

## 3. Production Starlette Server & REST Contract (`server.py` / `api/index.py`)

* Lightweight ASGI stack (`starlette`, `uvicorn`, `numpy`, `pydantic`, `scipy`) with Vercel `__path__` rewrite parity (`vercel.json`).
* Live Smart Data Guard (`marvi_guard/detector.py`) seeded with verified station histories (`seed_history`) and live `AgronomicAdvisor` (`marvi_advisory/advisor.py`).
* Endpoints: `/api/wells`, `/api/forecast`, `/api/metrics`, `/api/provenance`, `/api/advisory`, `/api/guard/validate`, `/api/v1/ourwater/readings`, `/api/v1/advisory/village`.
