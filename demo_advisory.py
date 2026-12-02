#!/usr/bin/env python3
"""Interactive Terminal Showcase for MARVI Agronomic Advisory on Real NWDP Stations."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from marvi_advisory.models import WellDimensions
from marvi_advisory.advisor import AgronomicAdvisor


def main():
    with open(os.path.join("data", "marvi_wells_real.json"), "r", encoding="utf-8") as f:
        wells = json.load(f)["wells"]
    with open(os.path.join("data", "marvi_real_forecasts.json"), "r", encoding="utf-8") as f:
        forecasts = json.load(f)

    advisor = AgronomicAdvisor()
    showcase_ids = ["RJGW_7947", "RJGW_WARNI", "RJGW_PURIYA"]
    selected = [w for w in wells if w["well_id"] in showcase_ids]

    print("=" * 78)
    print("  MARVI VILLAGE AGRONOMIC ADVISORY (VERIFIED REAL NWDP STATIONS)")
    print("=" * 78)
    for w in selected:
        wid = w["well_id"]
        dims = WellDimensions(
            well_id=wid,
            farmer_name=w["name"],
            village=w["village"],
            total_depth_m=w["total_depth_m"],
            radius_m=w["diameter_m"] / 2.0,
            farm_area_bighas=4.0,
        )
        rep = advisor.generate_advisory(
            well=dims,
            current_water_depth_m=w["current_depth_m"],
            pred_60d_depth_m=w["pred_60d_depth_m"],
            pred_90d_depth_m=w["pred_90d_depth_m"],
            anchor_date=w["latest_obs_date"],
        )
        print(f"\n[{rep.status.value}] {w['well_id']} - {w['name']} ({w['village']}) @ {w['latest_obs_date']}")
        print(f"  Current: {w['current_depth_m']}m | 60d: {w['pred_60d_depth_m']}m | 90d: {w['pred_90d_depth_m']}m / {w['total_depth_m']}m")
        print(f"  Crop Mix: {w['recommended_crop']} | Usable Storage: {w['stored_litres']:,} L")
        if rep.economic_metrics:
            em = rep.economic_metrics
            print(
                f"  Economics: Net ₹{em.net_profit_inr:,} (Lift Surcharge: ₹{em.pumping_surcharge_inr:,} @ {em.effective_lift_depth_m}m) | "
                f"PWP: {em.physical_water_productivity_kg_m3} kg/m³ | EWP: ₹{em.economic_water_productivity_inr_m3}/m³ | "
                f"Inflow Needed: {em.daily_recuperation_needed_m3_day} m³/day"
            )
        print(f"  Guidance: {rep.primary_recommendation}")


if __name__ == "__main__":
    main()
