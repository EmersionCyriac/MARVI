# Smart MARVI — Dharta & Bhinder AI Groundwater Decision System

Zero-synthetic community & telemetry groundwater forecasting platform for southern Rajasthan (**Dharta / Bhinder / Vallabhnagar / Mavli / Kurabad / Badgaon** watersheds, Udaipur District), built on genuine GoI NWDP (CGWB + Rajasthan GWD), ECMWF ERA5-Land, NASA POWER, Copernicus GLO-30 DEM, and Google Dynamic World V1 data.

## Core Architecture

```
marvi_pipeline/   # Real NWDP / ERA5-Land / NASA POWER / GEE EO ingestion & sequence builder
marvi_model/      # Physics-informed dual-horizon MARVILSTM & PhysicsInformedLoss (PyTorch)
marvi_guard/      # 3-layer Smart Data Guard (PhysicalBounds + EKF Temporal + Spatial Neighbor)
marvi_advisory/   # Rabi water volume & crop planning advisor + ICAR/MSP economics
static/           # Zero-synthetic Leaflet GIS map, Chart.js forecaster, Simulator, Guard UI
server.py         # Starlette ASGI backend + OurWater REST APIs
api/index.py      # Serverless ASGI dispatcher with vercel.json __path__ rewrite handling
```

## Quick Start (Local)

```bash
# 1. Run full unit & API integration tests (19 tests)
./bin/pytest -v tests/

# 2. Rebuild real NWDP+EO ingestion datasets and train models (optional if artifacts exist)
./bin/python -m marvi_pipeline.ingest_real_marvi
./bin/python train_model.py

# 3. Launch local Starlette server
./bin/uvicorn server:app --host 127.0.0.1 --port 8080
```
