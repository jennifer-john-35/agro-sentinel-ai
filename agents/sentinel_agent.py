import requests
import os
from dotenv import load_dotenv

load_dotenv()

LAT = float(os.getenv("KALABURAGI_LAT", 17.3297))
LON = float(os.getenv("KALABURAGI_LON", 76.8343))

def get_weather():
    url = (
        f"https://api.open-meteo.com/v1/forecast"
        f"?latitude={LAT}&longitude={LON}"
        f"&current=temperature_2m,relative_humidity_2m,precipitation"
        f"&daily=precipitation_sum,temperature_2m_max,temperature_2m_min"
        f"&timezone=Asia/Kolkata"
        f"&forecast_days=3"
    )
    r = requests.get(url, timeout=10)
    return r.json()

def check_risk(weather_data):
    current = weather_data.get("current", {})
    humidity = current.get("relative_humidity_2m", 0)
    temp = current.get("temperature_2m", 0)
    risks = []
    if humidity > 85 and 25 <= temp <= 30:
        risks.append({
            "type": "fungal_blast",
            "severity": "HIGH",
            "message": "Fungal blast risk detected. Spray Carbendazim immediately.",
            "kannada": "Namaskara. Nimma Toor Dal beleya mele fungal blast antu 90% athanka ide. 6 ganteyalli Carbendazim spray maadi."
        })
    if humidity > 90:
        risks.append({
            "type": "blight",
            "severity": "MEDIUM",
            "message": "High humidity. Watch for blight in next 24 hours.",
            "kannada": "Thegi rogada athanka ide. Bageyinda gida galachiri."
        })
    if temp > 38:
        risks.append({
            "type": "heat_stress",
            "severity": "MEDIUM",
            "message": "Heat stress warning. Irrigate early morning.",
            "kannada": "Shegina oththa eide. Beligge niru haayi."
        })
    return risks

def run_sentinel_check():
    print("Running Sentinel check...")
    weather = get_weather()
    current = weather.get("current", {})
    print(f"Temperature: {current.get('temperature_2m')}°C")
    print(f"Humidity: {current.get('relative_humidity_2m')}%")
    print(f"Precipitation: {current.get('precipitation')}mm")
    risks = check_risk(weather)
    if risks:
        print(f"\n⚠️  {len(risks)} risk(s) detected:")
        for r in risks:
            print(f"  → [{r['severity']}] {r['message']}")
    else:
        print("\n✅ No risks detected. Crops looking good.")
    return weather, risks

if __name__ == "__main__":
    run_sentinel_check()
