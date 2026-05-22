"""
fetch_data.py
─────────────
Fetches U.S. Treasury Daily Yield Curve data from the official Treasury XML feed.
Source: https://home.treasury.gov/resource-center/data-chart-center/interest-rates/

Falls back to synthetic but realistic data when the live feed is unavailable
(e.g. offline environments, rate-limits, CI pipelines).
"""

import os
import xml.etree.ElementTree as ET

import numpy as np
import pandas as pd
import requests

# Canonical maturity labels in term order
MATURITIES = ["1M", "2M", "3M", "6M", "1Y", "2Y", "3Y", "5Y", "7Y", "10Y", "20Y", "30Y"]

# Map from our label → Treasury XML field name
_XML_FIELD = {
    "1M":  "BC_1MONTH",  "2M":  "BC_2MONTH",  "3M":  "BC_3MONTH",
    "6M":  "BC_6MONTH",  "1Y":  "BC_1YEAR",   "2Y":  "BC_2YEAR",
    "3Y":  "BC_3YEAR",   "5Y":  "BC_5YEAR",   "7Y":  "BC_7YEAR",
    "10Y": "BC_10YEAR",  "20Y": "BC_20YEAR",  "30Y": "BC_30YEAR",
}

_DS_NS = "http://schemas.microsoft.com/ado/2007/08/dataservices"
_ATOM  = "http://www.w3.org/2005/Atom"


# ─── Live data fetch ────────────────────────────────────────────────────────

def _fetch_year(year: int) -> pd.DataFrame:
    """Pull one calendar year from the Treasury XML feed."""
    url = (
        "https://home.treasury.gov/resource-center/data-chart-center/"
        f"interest-rates/pages/xml?data=daily_treasury_yield_curve"
        f"&field_tdr_date_value={year}"
    )
    r = requests.get(url, timeout=20)
    r.raise_for_status()

    tree = ET.fromstring(r.content)
    rows = []
    for entry in tree.iter(f"{{{_ATOM}}}entry"):
        props = entry.find(f".//{{{_DS_NS}[m]}}properties".replace("[m]", "/metadata"))
        # alternate namespace path
        props = entry.find(
            ".//{http://schemas.microsoft.com/ado/2007/08/dataservices/metadata}properties"
        )
        if props is None:
            continue

        def g(field):
            el = props.find(f"{{{_DS_NS}}}{field}")
            return el.text if el is not None else None

        rows.append({"Date": g("NEW_DATE"), **{m: g(f) for m, f in _XML_FIELD.items()}})

    df = pd.DataFrame(rows)
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
    for m in MATURITIES:
        df[m] = pd.to_numeric(df[m], errors="coerce")
    return df.dropna(subset=["Date"]).sort_values("Date").reset_index(drop=True)


# ─── Synthetic fallback ──────────────────────────────────────────────────────

def _synthetic() -> pd.DataFrame:
    """
    Generate 25 years of realistic synthetic yield-curve data (2000–2024).

    Behaviour is calibrated to reproduce well-known real-world episodes:
      • Secular decline in rates through 2020
      • GFC (2008–09): sharp drop in yields
      • COVID shock (2020): rates near zero
      • 2022–23 hiking cycle: inversion + sharp rise
    """
    np.random.seed(42)
    dates = pd.date_range("2000-01-03", "2024-12-31", freq="B")
    n = len(dates)
    t = np.linspace(0, 1, n)

    # -- 10Y base rate ---------------------------------------------------------
    base10 = (
        6.5
        - 3.5 * t                                        # secular downtrend
        + 1.2 * np.sin(2 * np.pi * t * 3)               # business-cycle waves
        + 0.4 * np.cumsum(np.random.randn(n) * 0.012)   # random drift
    )
    def _pulse(start, end, mag, width):
        mask = ((dates >= start) & (dates <= end)).astype(float)
        return mag * np.convolve(mask, np.ones(width) / width, mode="same")[:n]

    base10 -= _pulse("2008-09-01", "2009-06-30", 1.5, 120)   # GFC
    base10 -= _pulse("2020-03-01", "2020-12-31", 1.2,  60)   # COVID
    base10 += _pulse("2022-01-01", "2024-12-31", 2.5, 200)   # hike cycle
    base10  = np.clip(base10, 0.05, 8.5)

    # -- Inversion periods (short end > long end) ------------------------------
    inv_mask = (
        ((dates >= "2006-07-01") & (dates <= "2007-06-30")) |
        ((dates >= "2022-07-01") & (dates <= "2023-12-31"))
    ).astype(float)
    inv = np.convolve(inv_mask, np.ones(40) / 40, mode="same")[:n]

    # -- Term-structure offsets ------------------------------------------------
    OFFSETS = {
        "1M": -1.8, "2M": -1.6, "3M": -1.4, "6M": -1.0,
        "1Y": -0.7, "2Y": -0.3, "3Y": -0.1, "5Y":  0.1,
        "7Y":  0.25,"10Y": 0.0, "20Y": 0.4, "30Y": 0.6,
    }
    rows = {"Date": dates}
    for m, sp in OFFSETS.items():
        # During inversion, compress/flip the short end
        adj = sp * (1 - 1.4 * inv) if sp < 0 else sp
        rows[m] = np.clip(base10 + adj + np.random.randn(n) * 0.04, 0.01, 9.5)

    return pd.DataFrame(rows).reset_index(drop=True)


# ─── Public API ─────────────────────────────────────────────────────────────

def load_data(
    cache_path: str = "data/yields.parquet",
    years: range = range(2000, 2025),
    force_refresh: bool = False,
) -> pd.DataFrame:
    """
    Load yield-curve data, with caching.

    Priority:
      1. Local parquet cache (fast, offline-capable)
      2. Live Treasury XML feed (fetches & saves cache)
      3. Synthetic fallback (always works)
    """
    if not force_refresh and os.path.exists(cache_path):
        return pd.read_parquet(cache_path)

    print("⏳  Fetching live Treasury data …")
    frames = []
    for y in years:
        try:
            df = _fetch_year(y)
            if not df.empty:
                frames.append(df)
                print(f"   ✓ {y} ({len(df)} rows)")
        except Exception as exc:
            print(f"   ✗ {y}: {exc}")

    if frames:
        data = (
            pd.concat(frames, ignore_index=True)
            .drop_duplicates("Date")
            .sort_values("Date")
            .reset_index(drop=True)
        )
        data.to_parquet(cache_path, index=False)
        print(f"✅  Saved {len(data)} rows → {cache_path}")
        return data

    print("⚠️  Live fetch failed – falling back to synthetic data.")
    data = _synthetic()
    data.to_parquet(cache_path, index=False)
    return data


if __name__ == "__main__":
    df = load_data(force_refresh=True)
    print(df.tail(3).to_string())