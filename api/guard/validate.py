from http.server import BaseHTTPRequestHandler
import json
import os
import sys

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from marvi_guard.detector import SmartDataGuard
from marvi_guard.models import WaterReading
from datetime import datetime
import server
from starlette.applications import Starlette
from starlette.routing import Route

guard = server.detector


class handler(BaseHTTPRequestHandler):
    def do_POST(self):
        content_len = int(self.headers.get("Content-Length", 0))
        post_body = self.rfile.read(content_len)
        try:
            body = json.loads(post_body.decode("utf-8"))
        except Exception:
            body = {}

        well_id = body.get("well_id", "RJ-DHT-01")
        depth = float(body.get("depth_m", 10.0))
        is_pumping = bool(body.get("is_pumping", False))

        reading = WaterReading(
            well_id=well_id,
            timestamp=datetime.now(),
            depth_to_water_meters=depth,
            measured_by="Field Ingest",
            is_pump_running=is_pumping
        )
        res = guard.evaluate_reading(reading)
        flags = [{"code": f.code, "message": f.message, "severity": f.severity} for f in res.flags]
        result = {
            "status": res.status.name,
            "suggested_correction": res.suggested_correction,
            "flags": flags,
            "explanation": res.explanation,
            "ekf_predicted_depth": round(res.predicted_depth_m, 2) if res.predicted_depth_m else None,
            "ekf_velocity": round(res.velocity_m_per_day, 4) if res.velocity_m_per_day else None,
            "ekf_z_score": round(res.z_score, 2) if res.z_score else None
        }

        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(json.dumps(result).encode("utf-8"))


routes = [
    Route("/api/guard/validate", endpoint=server.post_guard_validate, methods=["POST"]),
    Route("/", endpoint=server.post_guard_validate, methods=["POST"])
]
app = Starlette(routes=routes)
