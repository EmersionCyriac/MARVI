"""Integration tests for Real Data MARVI Pipeline (ERA5-Land, NASA POWER, GoI NWDP)."""
import os
import pandas as pd
import numpy as np
import pytest

from marvi_pipeline.weather_fetcher import WeatherFetcher
from marvi_pipeline.groundwater_loader import GroundwaterLoader
from marvi_pipeline.feature_engineer import FeatureEngineer
from marvi_pipeline.sequence_builder import SequenceBuilder


def test_real_weather_fetcher():
    wf = WeatherFetcher(data_dir="data")
    df_era = wf.load_era5_weekly()
    assert len(df_era) > 400
    for col in ("date", "weekly_rain_mm", "et0_mm", "sm_7_28"):
        assert col in df_era.columns
    assert df_era["weekly_rain_mm"].isna().sum() == 0

    df_np = wf.fetch_nasa_power_daily(start_year=2018, end_year=2025)
    assert len(df_np) > 9000
    assert {"date", "rainfall_mm", "temp_mean_c", "solar_rad_mj"}.issubset(df_np.columns)


def test_real_groundwater_loader_telemetry():
    gl = GroundwaterLoader(data_dir="data")
    df_gwl = gl.load_station_weekly_telemetry("RJGW_7948", max_physical_depth_m=12.0)
    assert len(df_gwl) > 200
    assert (df_gwl["depth_to_water_m"] >= 0.15).all()
    assert (df_gwl["depth_to_water_m"] <= 12.0).all()


def test_feature_engineering_and_sequence_builder(tmp_path):
    wf = WeatherFetcher(data_dir="data")
    gl = GroundwaterLoader(data_dir="data")
    df_w = wf.load_era5_weekly()
    df_g = gl.load_station_weekly_telemetry("RJGW_7948", max_physical_depth_m=12.0)
    df_m = df_g.merge(df_w, on="date", how="inner").rename(columns={"weekly_rain_mm": "rainfall_mm", "et0_mm": "eto_mm"})
    df_m["t2m_c"] = 25.0
    df_feat = FeatureEngineer.engineer_features(df_m)
    assert "gwl_smooth_m" in df_feat.columns
    assert "cum_monsoon_rain_mm" in df_feat.columns

    sb = SequenceBuilder(data_dir=str(tmp_path), lookback_weeks=8, horizon_60d_weeks=8, horizon_90d_weeks=12)
    meta = sb.build_dataset(df_feat, save_filename="test_real_seq.npz")
    assert meta["total_sequences"] > 100
    assert os.path.exists(os.path.join(str(tmp_path), "test_real_seq.npz"))
    assert os.path.exists(os.path.join(str(tmp_path), "dataset_metadata.json"))
