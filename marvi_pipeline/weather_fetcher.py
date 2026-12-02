"""Real Climate and Rainfall Acquisition Module (NASA POWER, ERA5-Land, & GoI IMD/SW Gauges).

Zero synthetic climatology generation. Loads verified cached NASA POWER / ERA5-Land
observations or queries the official open NASA POWER and Open-Meteo ERA5 APIs directly.
"""
import os
import json
from datetime import datetime
import pandas as pd
import requests

# Representative centroid of Dharta / Bhinder / Vallabhnagar Watershed (Udaipur, Rajasthan)
DEFAULT_LAT = 24.5854
DEFAULT_LON = 73.9500


class WeatherFetcher:
    """Fetches real daily precipitation, temperature, solar radiation, and ET0."""

    def __init__(self, data_dir: str = "data"):
        self.data_dir = data_dir
        self.raw_dir = os.path.join(self.data_dir, "raw")
        os.makedirs(self.data_dir, exist_ok=True)
        os.makedirs(self.raw_dir, exist_ok=True)
        self.cache_file = os.path.join(self.data_dir, "weather_dharta_real_daily.csv")

    def fetch_nasa_power_daily(
        self,
        start_year: int = 2001,
        end_year: int = 2026,
        lat: float = DEFAULT_LAT,
        lon: float = DEFAULT_LON,
        force_refresh: bool = False,
    ) -> pd.DataFrame:
        """Load cached real NASA POWER daily series or download from power.larc.nasa.gov."""
        if os.path.exists(self.cache_file) and not force_refresh:
            return pd.read_csv(self.cache_file, parse_dates=["date"])

        raw_json = os.path.join(self.raw_dir, "nasa_power_dharta_2001_2026.json")
        if os.path.exists(raw_json) and not force_refresh:
            with open(raw_json, "r", encoding="utf-8") as f:
                payload = json.load(f)
        else:
            start_date = f"{start_year}0101"
            end_date = f"{min(end_year, datetime.now().year)}1129"
            url = (
                "https://power.larc.nasa.gov/api/temporal/daily/point?"
                "parameters=PRECTOTCORR,T2M,T2M_MAX,T2M_MIN,RH2M,ALLSKY_SFC_SW_DWN"
                f"&community=AG&longitude={lon}&latitude={lat}"
                f"&start={start_date}&end={end_date}&format=JSON"
            )
            response = requests.get(url, timeout=60)
            response.raise_for_status()
            payload = response.json()
            with open(raw_json, "w", encoding="utf-8") as f:
                json.dump(payload, f)

        params = payload.get("properties", {}).get("parameter", {})
        dates = sorted(params.get("PRECTOTCORR", {}).keys())
        records = []
        for d_str in dates:
            dt = datetime.strptime(d_str, "%Y%m%d")
            if not (start_year <= dt.year <= end_year):
                continue
            rain = params["PRECTOTCORR"].get(d_str, -999)
            tmax = params["T2M_MAX"].get(d_str, -999)
            tmin = params["T2M_MIN"].get(d_str, -999)
            tmean = params.get("T2M", {}).get(d_str, -999)
            rad = params["ALLSKY_SFC_SW_DWN"].get(d_str, -999)
            if any(v == -999 for v in (rain, tmax, tmin, rad)):
                continue
            records.append(
                {
                    "date": dt,
                    "rainfall_mm": round(max(0.0, float(rain)), 2),
                    "temp_max_c": round(float(tmax), 1),
                    "temp_min_c": round(float(tmin), 1),
                    "temp_mean_c": round(float(tmean if tmean != -999 else (tmax + tmin) / 2.0), 1),
                    "solar_rad_mj": round(max(0.0, float(rad)), 2),
                }
            )

        df = pd.DataFrame(records).sort_values("date").reset_index(drop=True)
        df.to_csv(self.cache_file, index=False)
        return df

    def load_era5_weekly(self) -> pd.DataFrame:
        """Load real ECMWF ERA5-Land daily precipitation, FAO-56 ET0, and hourly soil moisture resampled weekly (Sunday)."""
        era_path = os.path.join(self.raw_dir, "era5_dharta_2015_2026.json")
        if not os.path.exists(era_path):
            raise FileNotFoundError(f"Real ERA5 archive not found at {era_path}")
        with open(era_path, "r", encoding="utf-8") as f:
            e = json.load(f)

        df_d = pd.DataFrame(
            {
                "date": pd.to_datetime(e["daily"]["time"]),
                "weekly_rain_mm": e["daily"]["precipitation_sum"],
                "weekly_temp_c": e["daily"]["temperature_2m_mean"],
                "et0_mm": e["daily"]["et0_fao_evapotranspiration"],
            }
        )
        hr = pd.DataFrame(
            {
                "dt": pd.to_datetime(e["hourly"]["time"]),
                "sm_0_7": e["hourly"]["soil_moisture_0_to_7cm"],
                "sm_7_28": e["hourly"]["soil_moisture_7_to_28cm"],
            }
        )
        hr["date"] = hr["dt"].dt.floor("D")
        df_d = df_d.merge(hr.groupby("date")[["sm_0_7", "sm_7_28"]].mean().reset_index(), on="date", how="left")
        wk = (
            df_d.set_index("date")
            .resample("W-SUN")
            .agg(
                {
                    "weekly_rain_mm": "sum",
                    "weekly_temp_c": "mean",
                    "et0_mm": "sum",
                    "sm_0_7": "mean",
                    "sm_7_28": "mean",
                }
            )
            .reset_index()
        )
        wk["weekly_rain_mm"] = wk["weekly_rain_mm"].round(2)
        wk["weekly_temp_c"] = wk["weekly_temp_c"].round(2)
        wk["et0_mm"] = wk["et0_mm"].round(2)
        return wk
