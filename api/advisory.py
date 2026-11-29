from http.server import BaseHTTPRequestHandler
import json
import math
import os
import sys

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from marvi_advisory.advisor import AgronomicAdvisor
from marvi_advisory.models import WellDimensions, CropType
import server
from starlette.applications import Starlette
from starlette.routing import Route

advisor = AgronomicAdvisor()


def calculate_advisory_dict(depth_m=9.6, diameter_m=2.5, total_depth_m=18.0, area_ha=1.0):
    dims = WellDimensions(
        well_id="CUSTOM_SIM",
        farmer_name="Simulation",
        village="Dharta",
        total_depth_m=total_depth_m,
        radius_m=diameter_m / 2.0,
        farm_area_bighas=area_ha * 4.0
    )
    pred_60d = depth_m + 1.6
    pred_90d = depth_m + 3.0

    res = advisor.generate_advisory(
        well=dims,
        current_water_depth_m=depth_m,
        pred_60d_depth_m=pred_60d,
        pred_90d_depth_m=pred_90d
    )

    water_col = max(0.0, total_depth_m - depth_m)
    radius = diameter_m / 2.0
    tot_litres = int(math.pi * (radius ** 2) * water_col * 1000)

    wheat_pct = 0
    mustard_pct = 0
    chickpea_pct = 0
    fallow_pct = 0

    for plan in res.crop_allocations:
        if plan.crop_type == CropType.WHEAT:
            wheat_pct = int(plan.percentage_of_farm)
        elif plan.crop_type == CropType.MUSTARD:
            mustard_pct = int(plan.percentage_of_farm)
        elif plan.crop_type == CropType.CHICKPEA:
            chickpea_pct = int(plan.percentage_of_farm)
        elif plan.crop_type == CropType.FALLOW:
            fallow_pct = int(plan.percentage_of_farm)

    area_bighas = area_ha * 4.0
    w_bighas = area_bighas * (wheat_pct / 100.0)
    m_bighas = area_bighas * (mustard_pct / 100.0)
    c_bighas = area_bighas * (chickpea_pct / 100.0)

    base_cost = (w_bighas * 7000) + (m_bighas * 4500) + (c_bighas * 3500)
    gross_rev = (w_bighas * 18500) + (m_bighas * 14500) + (c_bighas * 12000)
    water_m3 = (w_bighas * 1125) + (m_bighas * 600) + (c_bighas * 450)
    yield_kg = (w_bighas * 875) + (m_bighas * 400) + (c_bighas * 325)

    pump_surcharge = 0
    if depth_m > 10.0:
        pump_surcharge = int(base_cost * ((depth_m - 10.0) * 0.025))

    total_cost = int(base_cost + pump_surcharge)
    net_profit = int(gross_rev - total_cost)
    ewp = round(net_profit / water_m3, 2) if water_m3 > 0 else 0.0
    pwp = round(yield_kg / water_m3, 2) if water_m3 > 0 else 0.0

    return {
        "status": res.status.value,
        "water_column_m": round(water_col, 2),
        "usable_storage_litres": int(res.usable_water_storage_litres),
        "total_storage_litres": tot_litres,
        "wheat_pct": wheat_pct,
        "mustard_pct": mustard_pct,
        "chickpea_pct": chickpea_pct,
        "fallow_pct": fallow_pct,
        "summary": res.primary_recommendation,
        "tips": res.water_saving_tips,
        "hedging_rule": "Sowing Choice Lock: Once chosen in mid-October, maintain crop hedge (50% Wheat / 50% Mustard). Use mid-season forecasts for deficit irrigation rationing.",
        "economic_metrics": {
            "cultivation_cost_inr": total_cost,
            "gross_revenue_inr": int(gross_rev),
            "net_profit_inr": net_profit,
            "pumping_surcharge_inr": pump_surcharge,
            "water_consumed_m3": round(water_m3, 1),
            "economic_water_productivity_inr_m3": ewp,
            "physical_water_productivity_kg_m3": pwp
        }
    }


class handler(BaseHTTPRequestHandler):
    def do_POST(self):
        content_len = int(self.headers.get("Content-Length", 0))
        post_body = self.rfile.read(content_len)
        try:
            body = json.loads(post_body.decode("utf-8"))
        except Exception:
            body = {}

        depth = float(body.get("depth_m", 10.0))
        diam = float(body.get("diameter_m", 2.5))
        total = float(body.get("total_depth_m", 18.0))
        area = float(body.get("area_ha", 1.0))

        advisory = calculate_advisory_dict(depth, diam, total, area)

        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(json.dumps(advisory).encode("utf-8"))


routes = [
    Route("/api/advisory", endpoint=server.post_advisory, methods=["POST"]),
    Route("/", endpoint=server.post_advisory, methods=["POST"])
]
app = Starlette(routes=routes)
