"""Unit tests for Smart Data Guard (Physical Bounds + EKF + Spatial Rules) on real NWDP stations."""
from datetime import datetime, timedelta
import numpy as np
import pytest

from marvi_guard.detector import SmartDataGuard
from marvi_guard.models import WellMetadata, WaterReading, HistoricalRecord, ValidationStatus, AquiferType


@pytest.fixture
def guard_engine():
    guard = SmartDataGuard()
    stations = [
        WellMetadata(well_id="RJGW_7947", name="Bhatewer Community Dug Well", village="Bhatewer", latitude=24.615790, longitude=74.009180, total_depth_meters=19.5, diameter_meters=3.0, aquifer_type=AquiferType.HARD_ROCK_FRACTURED),
        WellMetadata(well_id="RJGW_7948", name="Bhatewer GWD Piezometer", village="Bhatewer", latitude=24.611379, longitude=74.010975, total_depth_meters=80.0, diameter_meters=0.15, aquifer_type=AquiferType.HARD_ROCK_FRACTURED),
        WellMetadata(well_id="RJGW_WARNI", name="Warni Stress Dug Well", village="Warni", latitude=24.563300, longitude=74.225500, total_depth_meters=22.0, diameter_meters=3.0, aquifer_type=AquiferType.HARD_ROCK_FRACTURED),
        WellMetadata(well_id="RJGW_PURIYA", name="Puriya Kheri Hard-Rock Dug Well", village="Puriya Kheri", latitude=24.716200, longitude=73.981200, total_depth_meters=18.0, diameter_meters=3.0, aquifer_type=AquiferType.HARD_ROCK_FRACTURED),
    ]
    base_dt = datetime(2026, 9, 1)
    # Seed 8 weeks of physically plausible dry-season post-monsoon recession trajectories
    seeds = {
        "RJGW_7947": [4.9 + 0.06 * i for i in range(8)],
        "RJGW_7948": [2.2 + 0.03 * i for i in range(8)],
        "RJGW_WARNI": [17.0 + 0.06 * i for i in range(8)],
        "RJGW_PURIYA": [8.6 + 0.08 * i for i in range(8)],
    }
    for st in stations:
        guard.register_well(st)
        guard.seed_history(
            st.well_id,
            [
                HistoricalRecord(
                    timestamp=base_dt + timedelta(weeks=i),
                    depth_to_water_meters=round(seeds[st.well_id][i], 2),
                    rainfall_mm=0.0,
                )
                for i in range(8)
            ],
        )
    return guard


def test_clean_reading_accepted(guard_engine):
    reading = WaterReading(
        well_id="RJGW_7947",
        timestamp=datetime(2026, 10, 27),
        depth_to_water_meters=5.42,
        measured_by="GWD Observer",
        is_pump_running=False,
    )
    res = guard_engine.evaluate_reading(reading)
    assert res.status == ValidationStatus.ACCEPTED
    assert res.ekf_predicted_depth is not None
    assert abs(res.ekf_z_score) < 3.0


def test_negative_depth_rejected(guard_engine):
    reading = WaterReading(
        well_id="RJGW_7947",
        timestamp=datetime(2026, 10, 27),
        depth_to_water_meters=-2.5,
        measured_by="Volunteer",
        is_pump_running=False,
    )
    res = guard_engine.evaluate_reading(reading)
    assert res.status == ValidationStatus.REJECTED
    assert any(f.severity == "ERROR" for f in res.flags)


def test_exceeds_bedrock_depth_rejected(guard_engine):
    reading = WaterReading(
        well_id="RJGW_7947",
        timestamp=datetime(2026, 10, 27),
        depth_to_water_meters=54.0,
        measured_by="Volunteer",
        is_pump_running=False,
    )
    res = guard_engine.evaluate_reading(reading)
    assert res.status == ValidationStatus.REJECTED
    assert res.suggested_correction == pytest.approx(5.4, abs=0.2)


def test_decimal_slip_flagged_with_correction(guard_engine):
    reading = WaterReading(
        well_id="RJGW_WARNI",
        timestamp=datetime(2026, 10, 27),
        depth_to_water_meters=175.0,
        measured_by="Volunteer",
        is_pump_running=False,
    )
    res = guard_engine.evaluate_reading(reading)
    assert res.status == ValidationStatus.REJECTED
    assert res.suggested_correction == pytest.approx(17.5, abs=0.2)


def test_active_pump_drawdown_flagged(guard_engine):
    reading = WaterReading(
        well_id="RJGW_PURIYA",
        timestamp=datetime(2026, 10, 27),
        depth_to_water_meters=13.5,
        measured_by="Volunteer",
        is_pump_running=True,
    )
    res = guard_engine.evaluate_reading(reading)
    assert res.status == ValidationStatus.FLAGGED
    assert any("PUMP" in f.code.upper() for f in res.flags)


def test_cold_trail_still_flags_active_pump_drawdown(guard_engine):
    # More than 45 days after last seed reading (2026-10-20 -> 2027-02-01 = 104 days)
    reading = WaterReading(
        well_id="RJGW_7947",
        timestamp=datetime(2027, 2, 1),
        depth_to_water_meters=11.0,
        measured_by="Volunteer",
        is_pump_running=True,
    )
    res = guard_engine.evaluate_reading(reading)
    codes = {f.code for f in res.flags}
    assert res.status == ValidationStatus.FLAGGED
    assert "INFO_COLD_TRAIL_REANCHOR" in codes
    assert "WARN_PUMP_ACTIVE_DRAWDOWN" in codes


def test_spatial_neighborhood_outlier_flagged(guard_engine):
    # Two nearby stations within 2 km of RJGW_7947 reporting shallow ~2.3m - 5.3m water:
    # add a 2nd nearby neighbor (RJGW_7948 is ~0.52 km from RJGW_7947) and trigger >3.5m spatial gap
    guard = guard_engine
    guard.register_well(
        WellMetadata(
            well_id="RJGW_NEAR",
            name="Bhatewer Farm Dug Well",
            village="Bhatewer",
            latitude=24.614500,
            longitude=74.010200,
            total_depth_meters=20.0,
            diameter_meters=3.0,
            aquifer_type=AquiferType.HARD_ROCK_FRACTURED,
        )
    )
    guard.seed_history(
        "RJGW_NEAR",
        [
            HistoricalRecord(
                timestamp=datetime(2026, 10, 20),
                depth_to_water_meters=4.5,
                rainfall_mm=0.0,
            )
        ],
    )
    # Latest neighbors RJGW_7948 (~2.41m) & RJGW_NEAR (~4.5m) -> median ~3.45m; reading 14.0m deviates >3.5m
    reading = WaterReading(
        well_id="RJGW_7947",
        timestamp=datetime(2026, 10, 27),
        depth_to_water_meters=14.0,
        measured_by="Volunteer",
        is_pump_running=False,
    )
    res = guard.evaluate_reading(reading)
    assert res.status == ValidationStatus.FLAGGED
    assert any(f.code == "WARN_SPATIAL_OUTLIER" for f in res.flags)
