"""Data loading + cleaning. Mirrors the cleaning steps of the EDA notebook exactly."""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

DEFAULT_CSV = "eda_ev_charging_dataset.csv"

NUMERIC_IMPUTE = [
    "queue_wait_time_min", "battery_capacity_kWh", "price_per_kWh_inr",
    "total_cost_inr", "station_age_years", "distance_to_next_station_km",
]
CATEGORICAL_IMPUTE = ["weather_condition", "network_operator"]

REQUIRED_COLUMNS = [
    "session_id", "station_id", "city", "state", "region", "session_date",
    "hour_of_day", "is_weekend", "charger_level", "connector_type",
    "network_operator", "vehicle_type", "battery_capacity_kWh",
    "start_soc_percent", "end_soc_percent", "energy_consumed_kWh",
    "charging_duration_min", "price_per_kWh_inr", "total_cost_inr",
    "queue_wait_time_min", "station_total_ports", "ports_in_use_at_start",
    "station_utilization_percent", "distance_to_next_station_km",
    "station_age_years", "weather_condition", "renewable_source_flag",
    "fault_reported", "session_status",
]

MONTH_ORDER = ["January", "February", "March", "April", "May", "June", "July",
               "August", "September", "October", "November", "December"]
DAY_ORDER = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def find_default_csv() -> Path | None:
    here = Path(__file__).parent
    for p in (here / DEFAULT_CSV, here / "data" / DEFAULT_CSV, Path.cwd() / DEFAULT_CSV):
        if p.exists():
            return p
    return None


def validate_columns(df: pd.DataFrame) -> list[str]:
    return [c for c in REQUIRED_COLUMNS if c not in df.columns]


def clean(raw: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Apply the notebook's cleaning pipeline. Returns (clean_df, cleaning_report)."""
    df = raw.copy()
    report: dict = {"rows_raw": len(df), "cols_raw": df.shape[1]}

    # missing values BEFORE any treatment (for the Data Quality page)
    miss = df.isnull().sum()
    report["missing_before"] = (
        pd.DataFrame({"Missing": miss, "Percent": (miss / len(df) * 100).round(2)})
        .query("Missing > 0").sort_values("Missing", ascending=False)
    )

    df["session_date"] = pd.to_datetime(df["session_date"])

    report["duplicates"] = int(df.duplicated().sum())
    df = df.drop_duplicates().reset_index(drop=True)
    report["rows_clean"] = len(df)

    # recompute missing after de-duplication, as in the notebook
    miss2 = df.isnull().sum()
    report["missing_after_dedup"] = (
        pd.DataFrame({"Missing": miss2, "Percent": (miss2 / len(df) * 100).round(2)})
        .query("Missing > 0").sort_values("Missing", ascending=False)
    )

    for col in NUMERIC_IMPUTE:
        df[col] = df[col].fillna(df[col].median())
    for col in CATEGORICAL_IMPUTE:
        df[col] = df[col].fillna(df[col].mode()[0])

    bad_soc = df["end_soc_percent"] > 100
    report["invalid_soc"] = int(bad_soc.sum())
    df.loc[bad_soc, "end_soc_percent"] = np.nan
    df["end_soc_percent"] = df["end_soc_percent"].fillna(df["end_soc_percent"].median())

    bad_energy = df["energy_consumed_kWh"] < 0
    report["negative_energy"] = int(bad_energy.sum())
    df.loc[bad_energy, "energy_consumed_kWh"] = np.nan
    df["energy_consumed_kWh"] = df["energy_consumed_kWh"].fillna(df["energy_consumed_kWh"].median())

    d = df["session_date"].dt
    df["year"] = d.year
    df["month"] = d.month
    df["month_name"] = d.month_name()
    df["day_name"] = d.day_name()
    df["quarter"] = d.quarter

    report["missing_after"] = int(df.isnull().sum().sum())
    return df, report


def outlier_summary(df: pd.DataFrame, cols: list[str]) -> pd.DataFrame:
    rows = []
    for c in cols:
        q1, q3 = df[c].quantile(0.25), df[c].quantile(0.75)
        iqr = q3 - q1
        lo, hi = q1 - 1.5 * iqr, q3 + 1.5 * iqr
        n = int(((df[c] < lo) | (df[c] > hi)).sum())
        rows.append([c, q1, q3, lo, hi, n, round(n / len(df) * 100, 2)])
    return pd.DataFrame(rows, columns=["Column", "Q1", "Q3", "Lower Bound", "Upper Bound",
                                       "Outliers", "Outlier %"])
