# # fitbit_github.py
# import requests
# import pandas as pd
# import time
# from pathlib import Path
# from fitbit_utils import get_dummy_fitbit_data
#
# # sample public raw URLs with smartwatch-like metrics (replace if you have other URLs)
# DEFAULT_HR_URL = "https://raw.githubusercontent.com/microsoft/Smartwatch-Data/master/data/heart-rate.json"
# DEFAULT_CAL_URL = "https://raw.githubusercontent.com/microsoft/Smartwatch-Data/master/data/calories.json"
# DEFAULT_STEPS_URL = "https://raw.githubusercontent.com/microsoft/Smartwatch-Data/master/data/steps.json"
#
# def fetch_json(url, timeout=6):
#     try:
#         r = requests.get(url, timeout=timeout)
#         r.raise_for_status()
#         return r.json()
#     except Exception:
#         return None
#
# def parse_latest_from_json_list(json_data, value_key_candidates=("heart_rate","value","calories","steps")):
#     if not json_data:
#         return None
#     if isinstance(json_data, list) and len(json_data) > 0:
#         last = json_data[-1]
#         # try common keys
#         for k in value_key_candidates:
#             if k in last:
#                 return last[k]
#         # try nested
#         if isinstance(last, dict):
#             vals = list(last.values())
#             for v in vals:
#                 if isinstance(v, (int, float)):
#                     return v
#     # fallback
#     return None
#
# def get_fitbit_like_from_github(hr_url=DEFAULT_HR_URL, cal_url=DEFAULT_CAL_URL, steps_url=DEFAULT_STEPS_URL):
#     """Return dict with: steps, calories, heart_rate, water_ml (est), sugar_g (est)"""
#     hr_json = fetch_json(hr_url)
#     cal_json = fetch_json(cal_url)
#     steps_json = fetch_json(steps_url)
#
#     hr = parse_latest_from_json_list(hr_json) or 70
#     calories = parse_latest_from_json_list(cal_json) or 2000
#     steps = parse_latest_from_json_list(steps_json) or 6000
#
#     # best-effort estimates for water and sugar if not present
#     # simple heuristic: water_ml = 1800 + (steps/10000)*800
#     try:
#         water_ml = int(1800 + (int(steps) / 10000.0) * 800)
#     except Exception:
#         water_ml = 1800
#
#     # sugar estimate: base 20g, more if calories very high
#     try:
#         sugar_g = int(20 + max(0, (int(calories) - 1800) / 50))
#     except Exception:
#         sugar_g = 20
#
#     return {
#         "steps": int(steps),
#         "calories": int(calories),
#         "heart_rate": int(hr),
#         "water_ml": int(water_ml),
#         "sugar_g": int(sugar_g),
#         "source": "github_or_dummy"
#     }
#
# def get_fitbit_data_with_fallback():
#     try:
#         # try GitHub
#         data = get_fitbit_like_from_github()
#         # if values look invalid, fallback
#         if data["steps"] <= 0 or data["calories"] <= 0:
#             raise ValueError("invalid")
#         return data
#     except Exception:
#         # fallback to your dummy generator (keeps structure)
#         df = get_dummy_fitbit_data(days=1)
#         row = df.iloc[-1]
#         return {
#             "steps": int(row["Steps"]),
#             "calories": int(row["CaloriesBurned"]),
#             "heart_rate": int(row["HeartRate"]),
#             "water_ml": 1800,
#             "sugar_g": 20,
#             "source": "dummy"
#         }
#
# import json
# from pathlib import Path
# from fitbit_utils import get_dummy_fitbit_data
#
# LOCAL_FILE = Path("data/fitbit_saved.json")
#
#
# def get_fitbit_data():
#     try:
#         with open(LOCAL_FILE, "r") as f:
#             return json.load(f)
#     except Exception:
#         df = get_dummy_fitbit_data(days=1).iloc[-1]
#         return {
#             "steps": int(df["Steps"]),
#             "calories": int(df["CaloriesBurned"]),
#             "heart_rate": int(df["HeartRate"]),
#             "water_ml": 1800,
#             "sugar_g": 20,
#             "source": "dummy_fallback"
#         }


# fitbit.py
import json
import os
import requests

LOCAL_FILE = "fitbit_cached.json"
GITHUB_URL = "https://raw.githubusercontent.com/<USERNAME>/<REPO>/main/fitbit_data.json"


def save_local_data(data):
    """Save Fitbit data locally for caching."""
    with open(LOCAL_FILE, "w") as f:
        json.dump(data, f, indent=2)


def load_local_data():
    """Load Fitbit data if local cache exists."""
    if os.path.exists(LOCAL_FILE):
        try:
            with open(LOCAL_FILE, "r") as f:
                return json.load(f)
        except:
            return None
    return None


def fetch_from_github():
    """Try to fetch live Fitbit data from GitHub."""
    try:
        response = requests.get(GITHUB_URL, timeout=5)
        if response.status_code == 200:
            data = response.json()
            save_local_data(data)         # ⬅ NEW: save GitHub data locally
            return data
    except:
        return None
    return None


def get_fitbit_data_with_fallback():
    """
    Logic:
    1. Try GitHub → save result locally
    2. If GitHub fails → use local file
    3. If local also unavailable → return dummy default
    """

    # Step 1 — Try GitHub
    github_data = fetch_from_github()
    if github_data:
        return github_data

    # Step 2 — Fallback to local cache
    local_data = load_local_data()
    if local_data:
        return local_data

    # Step 3 — Final fallback (dummy values)
    dummy = {
        "steps": 6500,
        "calories": 2100,
        "heart_rate": 78,
        "water_ml": 1600,
        "sugar_g": 42
    }
    save_local_data(dummy)  # Save a default cache
    return dummy
