"""Real Groundwater Observation Loader (GoI NWDP CGWB + Rajasthan GWD).

Zero synthetic generation. Loads and cleans empirical 6-hourly telemetry and manual
open dug-well / piezometer observations from Rajasthan GWD and CGWB CSV archives.
"""
import os
import pandas as pd
import numpy as np


class GroundwaterLoader:
    """Loads genuine GoI NWDP telemetry & manual observation records for Dharta / Udaipur."""

    def __init__(self, data_dir: str = "data"):
        self.data_dir = data_dir
        self.raw_dir = os.path.join(self.data_dir, "raw")
        os.makedirs(self.data_dir, exist_ok=True)
        self.gwl_file = os.path.join(self.data_dir, "marvi_weekly_real.csv")

    def load_station_weekly_telemetry(
        self,
        station_id: str = "RJGW_7948",
        max_physical_depth_m: float = 25.0,
        interpolate_gap_weeks: int = 4,
    ) -> pd.DataFrame:
        """Load 6-hourly CGWB / Rajasthan GWD telemetry and aggregate by weekly Sunday median."""
        frames = []
        for fname in [
            "sgwd_tel_rj_21_25.csv",
            "sgwd_tel_rj_26_30.csv",
            "cgwb_tel_rj_21_25.csv",
            "cgwb_tel_rj_26_30.csv",
        ]:
            fpath = os.path.join(self.raw_dir, fname)
            if not os.path.exists(fpath):
                continue
            df = pd.read_csv(fpath, low_memory=False)
            if "Station" not in df.columns:
                continue
            sub = df[df["Station"].astype(str).str.strip().str.upper() == station_id.strip().upper()].copy()
            if not sub.empty:
                frames.append(sub)

        if not frames:
            raise FileNotFoundError(f"No real NWDP telemetry found for station '{station_id}' in {self.raw_dir}")

        raw = pd.concat(frames, ignore_index=True)
        raw["dt"] = pd.to_datetime(raw["Data Acquisition Time"], dayfirst=True, errors="coerce")
        gwl_col = [c for c in raw.columns if "groundwater level" in c.lower() or "telemetry" in c.lower()]
        val_col = gwl_col[0] if gwl_col else raw.columns[20]
        raw["depth_to_water_m"] = pd.to_numeric(raw[val_col], errors="coerce").abs()
        raw = raw.dropna(subset=["dt", "depth_to_water_m"])
        raw = raw[(raw["depth_to_water_m"] >= 0.15) & (raw["depth_to_water_m"] <= max_physical_depth_m)].copy()

        # Weekly median eliminates transient electronic spikes and active pumping cones cleanly
        wk = raw.set_index("dt")["depth_to_water_m"].sort_index().resample("W-SUN").median().dropna()
        full_idx = pd.date_range(wk.index.min(), wk.index.max(), freq="W-SUN")
        wk_interp = wk.reindex(full_idx).interpolate(limit=interpolate_gap_weeks).dropna()

        out = pd.DataFrame(
            {
                "date": wk_interp.index,
                "well_id": station_id,
                "depth_to_water_m": np.round(wk_interp.values, 2),
                "is_observed_week": wk_interp.index.isin(wk.index),
            }
        )
        return out.reset_index(drop=True)

    def load_bhinder_manual_wells(self) -> pd.DataFrame:
        """Load genuine 2011-2024 Rajasthan GWD manual observations (DW & PZ) across Bhinder / Udaipur."""
        m_path = os.path.join(self.raw_dir, "sgwd_man_m_rj_11_24.csv")
        if not os.path.exists(m_path):
            raise FileNotFoundError(f"Missing real manual observation archive: {m_path}")
        df = pd.read_csv(m_path, low_memory=False)
        df["lat"] = pd.to_numeric(df["Latitude"], errors="coerce")
        df["lon"] = pd.to_numeric(df["Longitude"], errors="coerce")
        df["depth_to_water_m"] = pd.to_numeric(df["Water Level"], errors="coerce").abs()
        df["well_depth_bgl_m"] = pd.to_numeric(df["Depth_bgl"], errors="coerce")
        df["date"] = pd.to_datetime(df["Date"], dayfirst=True, errors="coerce")
        df["block"] = df["Block"].astype(str).str.strip()
        df["village"] = df["Village "].astype(str).str.strip()
        df["formation"] = df["Hyd_Formation"].astype(str).str.strip()
        df["well_type"] = df["Type of Well"].astype(str).str.strip()
        return df.dropna(subset=["date", "depth_to_water_m", "lat", "lon"]).reset_index(drop=True)
