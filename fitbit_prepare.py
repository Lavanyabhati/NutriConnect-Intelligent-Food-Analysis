import requests, json
from pathlib import Path
from datetime import datetime
from fitbit_utils import get_dummy_fitbit_data

HR_URL = "https://raw.githubusercontent.com/karpathy/nbcast/master/data/hr_sample.json"
STEPS_URL = "https://raw.githubusercontent.com/karpathy/nbcast/master/data/steps_sample.json"

DATA_DIR = Path("data")
DATA_DIR.mkdir(exist_ok=True)

LOCAL_FILE = DATA_DIR / "fitbit_saved.json"


def fetch(url):
    """Safely fetch JSON from URL."""
    try:
        r = requests.get(url, timeout=5)
        r.raise_for_status()
        return r.json()
    except Exception:
        return None


def parse_latest(json_list, key="value"):
    """Pick last entry value."""
    if isinstance(json_list, list) and len(json_list) > 0:
        last = json_list[-1]
        return int(last.get(key, 0))
    return None


def save_one_time():
    print("Preparing data...")

    hr_json = fetch(HR_URL)
    steps_json = fetch(STEPS_URL)

    if hr_json and steps_json:
        hr = parse_latest(hr_json, "value") or 70
        steps = parse_latest(steps_json, "value") or 6000
        calories = int(1800 + (steps / 10000) * 1000)

        data = {
            "timestamp": datetime.now().isoformat(),
            "steps": steps,
            "calories": calories,
            "heart_rate": hr,
            "water_ml": 1800,
            "sugar_g": 20,
            "source": "github_cached"
        }
    else:
        # fallback = 1-day dummy
        df = get_dummy_fitbit_data(days=1).iloc[-1]
        data = {
            "timestamp": datetime.now().isoformat(),
            "steps": int(df["Steps"]),
            "calories": int(df["CaloriesBurned"]),
            "heart_rate": int(df["HeartRate"]),
            "water_ml": 1800,
            "sugar_g": 20,
            "source": "dummy_cached"
        }

    with open(LOCAL_FILE, "w") as f:
        json.dump(data, f, indent=4)

    print("Saved local data →", LOCAL_FILE)


if __name__ == "__main__":
    save_one_time()
