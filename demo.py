#!/usr/bin/env python3
"""Interactive Showcase for Smart Data Guard (Extended Kalman Filter) on real NWDP stations."""
from datetime import datetime, timedelta
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from marvi_guard.detector import SmartDataGuard
from marvi_guard.models import WellMetadata, WaterReading, HistoricalRecord


def main():
    wells_path = os.path.join("data", "marvi_wells_real.json")
    with open(wells_path, "r", encoding="utf-8") as f:
        wells = json.load(f)["wells"]

    detector = SmartDataGuard()
    for w in wells[:6]:
        detector.register_well(
            WellMetadata(
                well_id=w["well_id"],
                name=w["name"],
                village=w["village"],
                latitude=w["lat"],
                longitude=w["lon"],
                total_depth_meters=float(w["total_depth_m"]),
                diameter_meters=float(w["diameter_m"]),
            )
        )
        hist = [
            HistoricalRecord(
                timestamp=datetime.strptime(r["date"][:10], "%Y-%m-%d"),
                depth_to_water_meters=float(r["depth_m"]),
                rainfall_mm=float(r.get("rainfall_mm", 0.0)),
            )
            for r in w.get("seed_history", [])
        ]
        if hist:
            detector.seed_history(w["well_id"], hist)

    print("=" * 72)
    print("   SMART MARVI DATA GUARD (EKF) - VERIFIED NWDP STATION VALIDATION")
    print("=" * 72)

    base = wells[0]
    next_dt = datetime.strptime(base["latest_obs_date"], "%Y-%m-%d") + timedelta(days=7)
    tests = [
        ("Normal Observation", WaterReading(well_id=base["well_id"], timestamp=next_dt, depth_to_water_meters=round(base["current_depth_m"] + 0.1, 2), measured_by="Observer", is_pump_running=False)),
        ("10x Decimal Slip Typo", WaterReading(well_id=base["well_id"], timestamp=next_dt, depth_to_water_meters=round(base["total_depth_m"] * 1.5, 1), measured_by="Volunteer", is_pump_running=False)),
        ("Active Motor Pump", WaterReading(well_id="RJGW_7947", timestamp=datetime(2023, 11, 17), depth_to_water_meters=9.4, measured_by="Volunteer", is_pump_running=True)),
        ("Negative Physical Error", WaterReading(well_id=base["well_id"], timestamp=next_dt, depth_to_water_meters=-1.2, measured_by="Volunteer", is_pump_running=False)),
    ]

    for label, r in tests:
        res = detector.evaluate_reading(r)
        print(f"\n[{label}] well={r.well_id} reading={r.depth_to_water_meters}m pump={r.is_pump_running}")
        print(f"  Status      : {res.status.name}")
        print(f"  Explanation : {res.explanation}")
        if res.suggested_correction is not None:
            print(f"  Correction  : {res.suggested_correction:.2f} m")
        if res.ekf_predicted_depth is not None:
            print(f"  EKF Pred    : {res.ekf_predicted_depth:.2f} m (Z={res.ekf_z_score:.2f})")


if __name__ == "__main__":
    main()
