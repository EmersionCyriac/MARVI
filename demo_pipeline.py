#!/usr/bin/env python3
"""Interactive Showcase for Real GoI NWDP + ERA5-Land Ingestion Pipeline."""
import os
import sys
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from marvi_pipeline.ingest_real_marvi import (
    load_real_rajasthan_rainfall_gauges,
    build_real_weekly_telemetry,
    build_real_rabi_dugwell_dataset,
    build_real_cgwb_quarterly_benchmark,
)


def main():
    print("=" * 72)
    print("  SMART MARVI 100% REAL-DATA HYDROLOGICAL INGESTION SHOWCASE")
    print("=" * 72)
    gauges = load_real_rajasthan_rainfall_gauges()
    print("\n1. Official Rajasthan SW Daily Rainfall Gauges:")
    print(gauges.to_string(index=False))

    wk = build_real_weekly_telemetry()
    dw = build_real_rabi_dugwell_dataset()
    cg = build_real_cgwb_quarterly_benchmark()
    print(f"\n2. Weekly 6-Hourly DWLR + ERA5-Land Rows : {len(wk)} across {wk['well_id'].nunique()} stations")
    print(f"3. Open Dug Well Nov->May Rabi Pairs      : {len(dw)} across {dw['village'].nunique()} villages")
    print(f"4. 30-Yr CGWB Nov->Jan (~60d) Pairs       : {len(cg)} across {cg['Station'].nunique()} stations")


if __name__ == "__main__":
    main()
