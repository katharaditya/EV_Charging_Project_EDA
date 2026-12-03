"""Creates a SYNTHETIC dataset with the same columns as the real one (for testing the app only).
Usage: python make_sample_data.py   -> data/sample_ev_charging.csv
"""
import numpy as np, pandas as pd
rng = np.random.default_rng(7)
n = 20000
cities = {"Delhi": ("Delhi", "North"), "Mumbai": ("Maharashtra", "West"), "Bengaluru": ("Karnataka", "South"),
          "Pune": ("Maharashtra", "West"), "Chennai": ("Tamil Nadu", "South"), "Hyderabad": ("Telangana", "South"),
          "Kolkata": ("West Bengal", "East"), "Jaipur": ("Rajasthan", "West"), "Kochi": ("Kerala", "South")}
cn = list(cities)
city = rng.choice(cn, n, p=[.2, .17, .15, .12, .1, .09, .07, .05, .05])
veh = rng.choice(["2-Wheeler", "4-Wheeler (Hatchback/Sedan)", "4-Wheeler (SUV)", "3-Wheeler", "E-Bus"], n,
                 p=[.38, .28, .16, .14, .04])
cap = {"2-Wheeler": 3, "4-Wheeler (Hatchback/Sedan)": 35, "4-Wheeler (SUV)": 55, "3-Wheeler": 8, "E-Bus": 200}
lvl = rng.choice(["Level 2 (AC)", "DC Fast Charger", "Level 1 (Slow AC)"], n, p=[.55, .33, .12])
kw = {"Level 1 (Slow AC)": 2, "Level 2 (AC)": 7, "DC Fast Charger": 40}
battery = np.array([cap[v] for v in veh]) * rng.uniform(.8, 1.2, n)
s0 = rng.uniform(5, 60, n); s1 = np.clip(s0 + rng.uniform(20, 70, n), 0, 100)
energy = battery * (s1 - s0) / 100
dur = energy / np.array([kw[l] for l in lvl]) * 60 * rng.uniform(.8, 1.3, n) + 3
price = rng.normal(13.6, 3.9, n).clip(4, 30)
ports = rng.integers(2, 12, n)
df = pd.DataFrame({
    "session_id": [f"SESS{i}" for i in range(n)],
    "station_id": [f"STN{x}" for x in rng.integers(1000, 3500, n)],
    "city": city, "state": [cities[c][0] for c in city], "region": [cities[c][1] for c in city],
    "session_date": pd.to_datetime("2023-01-01") + pd.to_timedelta(rng.integers(0, 1090, n), unit="D"),
    "hour_of_day": np.clip(rng.normal(14, 5.5, n).round(), 0, 23).astype(int),
    "is_weekend": rng.random(n) < .28, "charger_level": lvl,
    "connector_type": rng.choice(["Type 2 AC", "Bharat AC-001", "CCS2", "Bharat DC-001", "CHAdeMO"], n),
    "network_operator": rng.choice(["Tata Power EZ Charge", "IOCL Charging", "Ather Grid", "Fortum Charge & Drive", "Statiq"], n),
    "vehicle_type": veh, "battery_capacity_kWh": battery.round(2), "start_soc_percent": s0.round(1),
    "end_soc_percent": s1.round(1), "energy_consumed_kWh": energy.round(2), "charging_duration_min": dur.round(1),
    "price_per_kWh_inr": price.round(2), "total_cost_inr": (energy * price).round(2),
    "queue_wait_time_min": rng.gamma(2, 3, n).round(1), "station_total_ports": ports,
    "ports_in_use_at_start": (ports * rng.random(n)).astype(int),
    "station_utilization_percent": rng.uniform(0, 100, n).round(1),
    "distance_to_next_station_km": rng.gamma(2, 2, n).round(2), "station_age_years": rng.integers(0, 7, n).astype(float),
    "weather_condition": rng.choice(["Clear", "Cloudy", "Rainy", "Extreme Heat", "Foggy"], n, p=[.55, .17, .15, .09, .04]),
    "renewable_source_flag": rng.choice(["Yes", "No"], n, p=[.3, .7]),
    "fault_reported": rng.choice(["Yes", "No"], n, p=[.06, .94]),
    "session_status": rng.choice(["Completed", "Interrupted", "Failed to Start"], n, p=[.86, .10, .04]),
})
# inject the same data-quality problems the notebook found
for c, f in [("queue_wait_time_min", .05), ("battery_capacity_kWh", .03), ("weather_condition", .025), ("network_operator", .01)]:
    df.loc[rng.random(n) < f, c] = np.nan
df.loc[rng.random(n) < .006, "end_soc_percent"] = 120.0
df.loc[rng.random(n) < .009, "energy_consumed_kWh"] = -5.0
df = pd.concat([df, df.sample(int(n * .025), random_state=1)], ignore_index=True)
import pathlib; pathlib.Path("data").mkdir(exist_ok=True)
df.to_csv("data/sample_ev_charging.csv", index=False)
print("wrote data/sample_ev_charging.csv", df.shape)
