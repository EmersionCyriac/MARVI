"""End-to-end ASGI API & Zero-Synthetic Contract Tests for Smart MARVI."""
import asyncio
import json
import os
from urllib.parse import urlparse

from api.index import app


async def _call_asgi(method: str, url: str, body=None):
    u = urlparse(url)
    raw = json.dumps(body).encode() if body is not None else b""
    scope = {
        "type": "http",
        "method": method,
        "path": u.path,
        "query_string": u.query.encode(),
        "headers": [(b"content-type", b"application/json")] if body is not None else [],
    }
    sent = []

    async def receive():
        nonlocal raw
        b, raw = raw, b""
        return {"type": "http.request", "body": b, "more_body": False}

    async def send(msg):
        sent.append(msg)

    await app(scope, receive, send)
    status = sent[0]["status"]
    payload = b"".join(m.get("body", b"") for m in sent if m["type"] == "http.response.body")
    return status, json.loads(payload)


def test_real_api_endpoints_end_to_end():
    async def runner():
        s, wells = await _call_asgi("GET", "/api/wells")
        assert s == 200
        assert wells["zero_synthetic"] is True
        assert wells["count"] == 18
        assert len(wells["wells"]) == 18
        statuses = {w["status"] for w in wells["wells"]}
        assert {"GREEN", "AMBER"}.issubset(statuses)

        # Vercel __path__ rewrite parity
        s_rw, wells_rw = await _call_asgi("GET", "/api/index.py?__path__=wells")
        assert s_rw == 200
        assert wells_rw["count"] == 18

        s_fc, fc_pz = await _call_asgi("GET", "/api/forecast?well_id=RJGW_7948")
        assert s_fc == 200
        assert fc_pz["zero_synthetic"] is True
        assert fc_pz["elev_m"] is not None
        assert "pred_60d_low" in fc_pz and "pred_90d_high" in fc_pz
        assert fc_pz["pred_60d"][-1] == fc_pz["latest_pred_60d"]
        assert fc_pz["pred_90d"][-1] == fc_pz["latest_pred_90d"]
        idx90 = fc_pz["dates"].index(fc_pz["latest_verified_date_90d"])
        assert fc_pz["true_90d"][idx90] == fc_pz["latest_true_90d"]
        assert fc_pz["true_90d"][-1] is None

        s_dw, fc_dw = await _call_asgi("GET", "/api/forecast?well_id=RJGW_WARNI")
        assert s_dw == 200
        assert fc_dw["status"] == "AMBER"
        assert fc_dw["latest_pred_90d"] > fc_dw["latest_pred_60d"] > 17.4
        assert "pred_60d_low" in fc_dw and "pred_90d_high" in fc_dw
        assert "pred_rabi_may" not in fc_dw

        # Zero area / invalid numeric robustness check
        s_zero, adv_zero = await _call_asgi("POST", "/api/advisory", {"depth_m": 8.0, "diameter_m": 2.0, "total_depth_m": 18.0, "area_ha": 0.0})
        assert s_zero == 200
        assert adv_zero["economic_metrics"]["cultivation_cost_inr"] > 0

        s_m, m = await _call_asgi("GET", "/api/metrics")
        assert s_m == 200
        assert m["r2_60d"] > 0.85
        assert m["r2_90d"] > 0.75
        assert m["purge_gap_weeks"] == 14

        s_p, prov = await _call_asgi("GET", "/api/provenance")
        assert s_p == 200
        assert len(prov["raw_files_sha256"]) >= 16

        s_ow, ow = await _call_asgi("GET", "/api/v1/ourwater/readings")
        assert s_ow == 200
        assert ow["count"] == 18

        s_adv, adv = await _call_asgi("POST", "/api/advisory", {"depth_m": 15.5, "diameter_m": 2.5, "total_depth_m": 18.0, "area_ha": 1.0})
        assert s_adv == 200
        assert adv["status"] == "RED"
        em = adv["economic_metrics"]
        assert em["economic_water_productivity_inr_m3"] > 0
        assert em["physical_water_productivity_kg_m3"] > 0
        assert em["pumping_surcharge_inr"] > 0
        assert em["daily_recuperation_needed_m3_day"] == 7.5  # 2*450m3 = 900m3 / 120d

        s_g1, g1 = await _call_asgi("POST", "/api/guard/validate", {"well_id": "RJGW_7948", "depth_m": 124.0, "is_pumping": False})
        assert s_g1 == 200
        assert g1["status"] == "REJECTED"
        assert g1["suggested_correction"] == 12.4

        s_v, vil = await _call_asgi("POST", "/api/v1/advisory/village", {"well_id": "RJGW_WARNI", "depth_m": 17.4, "is_pumping": False, "area_ha": 1.0})
        assert s_v == 200
        assert vil["guard_verdict"]["status"] == "ACCEPTED"
        assert vil["advisory"]["status"] == "AMBER"
        assert vil["advisory_withheld"] is False

        # Hard-rejected negative depth must withhold advisory rather than score invalid depth
        s_neg, vil_neg = await _call_asgi("POST", "/api/v1/advisory/village", {"well_id": "RJGW_WARNI", "depth_m": -2.5, "is_pumping": False})
        assert s_neg == 200
        assert vil_neg["guard_verdict"]["status"] == "REJECTED"
        assert vil_neg["advisory_withheld"] is True
        assert vil_neg["advisory"] is None

        # 10x typo (124m on Bhatewer PZ -> 12.4m) evaluates on suggested correction explicitly
        s_fix, vil_fix = await _call_asgi("POST", "/api/v1/advisory/village", {"well_id": "RJGW_7948", "depth_m": 124.0, "is_pumping": False})
        assert s_fix == 200
        assert vil_fix["evaluated_with_suggested_correction"] is True
        assert vil_fix["evaluated_depth_m"] == 12.4
        assert vil_fix["advisory"] is not None

        # Verify GET /api/v1/ourwater/readings reflects live submission audit trail
        s_ow2, ow2 = await _call_asgi("GET", "/api/v1/ourwater/readings")
        assert s_ow2 == 200
        assert ow2["live_submissions_count"] >= 3

    asyncio.run(runner())
