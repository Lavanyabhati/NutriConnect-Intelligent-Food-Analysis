
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

def get_dummy_fitbit_data(days=7):
    """Generate Fitbit data for the past `days` days."""
    today = datetime.today()
    data = {
        "Date": [(today - timedelta(days=i)).strftime("%Y-%m-%d") for i in range(days)][::-1],
        "Steps": np.random.randint(4000, 12000, days),
        "CaloriesBurned": np.random.randint(1800, 2800, days),
        "ActiveMinutes": np.random.randint(30, 90, days),
        "HeartRate": np.random.randint(60, 100, days)
    }
    df = pd.DataFrame(data)
    return df

