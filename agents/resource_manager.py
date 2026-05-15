import requests
import os
from dotenv import load_dotenv
from datetime import datetime

load_dotenv()

LAT = float(os.getenv("KALABURAGI_LAT", 17.3297))
LON = float(os.getenv("KALABURAGI_LON", 76.8343))

CROP_WATER_NEEDS = {
    "toor":      {"daily_mm": 4.5, "critical_stages": ["flowering", "pod_fill"], "fertilizer": {"N":20,"P":50,"K":0}},
    "cotton":    {"daily_mm": 6.0, "critical_stages": ["boll_formation"], "fertilizer": {"N":120,"P":60,"K":60}},
    "sugarcane": {"daily_mm": 8.0, "critical_stages": ["grand_growth"], "fertilizer": {"N":275,"P":62,"K":115}},
    "soybean":   {"daily_mm": 4.0, "critical_stages": ["flowering","seed_fill"], "fertilizer": {"N":30,"P":60,"K":40}},
    "maize":     {"daily_mm": 5.5, "critical_stages": ["silking","grain_fill"], "fertilizer": {"N":120,"P":60,"K":40}},
    "wheat":     {"daily_mm": 4.0, "critical_stages": ["tillering","heading"], "fertilizer": {"N":120,"P":60,"K":40}},
    "rice":      {"daily_mm": 10.0,"critical_stages": ["panicle_init","heading"],"fertilizer": {"N":120,"P":60,"K":60}},
}

def get_weather_forecast():
    try:
        url = (
            f"https://api.open-meteo.com/v1/forecast"
            f"?latitude={LAT}&longitude={LON}"
            f"&current=temperature_2m,relative_humidity_2m,precipitation,et0_fao_evapotranspiration"
            f"&daily=precipitation_sum,et0_fao_evapotranspiration,temperature_2m_max,temperature_2m_min"
            f"&timezone=Asia/Kolkata&forecast_days=7"
        )
        r = requests.get(url, timeout=10)
        return r.json()
    except:
        return None

def get_irrigation_advice(crop="toor", acres=5, days_since_sowing=60):
    crop_data = CROP_WATER_NEEDS.get(crop, CROP_WATER_NEEDS["toor"])
    weather = get_weather_forecast()
    
    advice = []
    irrigation_needed = False
    water_deficit_mm = 0

    if weather:
        current = weather.get("current", {})
        daily = weather.get("daily", {})
        
        rain_7days = sum(daily.get("precipitation_sum", [0]*7))
        et0 = current.get("et0_fao_evapotranspiration", crop_data["daily_mm"])
        humidity = current.get("relative_humidity_2m", 60)
        temp = current.get("temperature_2m", 28)
        
        crop_et = et0 * 0.85
        water_deficit_mm = max(0, (crop_et * 7) - rain_7days)
        irrigation_needed = water_deficit_mm > 20

        if irrigation_needed:
            liters_per_acre = water_deficit_mm * 4046.86
            total_liters = liters_per_acre * acres
            advice.append({
                "type": "irrigation",
                "priority": "HIGH" if water_deficit_mm > 40 else "MEDIUM",
                "message": f"Water deficit of {water_deficit_mm:.1f}mm detected. Irrigate {total_liters/1000:.0f} KL total.",
                "kannada": f"Niru kammi ide ({water_deficit_mm:.0f}mm). {total_liters/1000:.0f} KL niru haayi.",
                "action": f"Apply {water_deficit_mm:.0f}mm irrigation across {acres} acres = {total_liters/1000:.0f} KL"
            })
        else:
            advice.append({
                "type": "irrigation",
                "priority": "LOW",
                "message": f"Adequate moisture. Rain forecast covers crop needs. No irrigation needed.",
                "kannada": "Niru saaku ide. Niru haakabeda.",
                "action": "Monitor soil moisture"
            })

        if humidity > 80 and temp > 25:
            advice.append({
                "type": "fungicide",
                "priority": "HIGH",
                "message": "High disease pressure. Apply protective fungicide.",
                "kannada": "Roga bathara haagu ide. Carbendazim spray maadi.",
                "action": "Spray Carbendazim 1g/L preventively"
            })

    # Fertilizer schedule based on days since sowing
    fert = crop_data["fertilizer"]
    if days_since_sowing < 15:
        advice.append({"type":"fertilizer","priority":"HIGH","message":f"Apply basal dose: P={fert['P']}kg/ha K={fert['K']}kg/ha at sowing","kannada":f"Beru gaduvige: P={fert['P']}kg/ha K={fert['K']}kg/ha haaki","action":f"Basal: DAP {fert['P']*2}kg/ha + MOP {fert['K']*1.67:.0f}kg/ha"})
    elif 25 <= days_since_sowing <= 35:
        advice.append({"type":"fertilizer","priority":"MEDIUM","message":f"Apply first top dress: N={fert['N']//2}kg/ha","kannada":f"Modalu soppu gaduvige: Urea {fert['N']//2*2.2:.0f}kg/ha haaki","action":f"Top dress 1: Urea {fert['N']//2*2.2:.0f}kg/ha"})
    elif 50 <= days_since_sowing <= 60:
        advice.append({"type":"fertilizer","priority":"MEDIUM","message":f"Apply second top dress: N={fert['N']//2}kg/ha","kannada":f"Yeradu soppu gaduvige: Urea {fert['N']//2*2.2:.0f}kg/ha haaki","action":f"Top dress 2: Urea {fert['N']//2*2.2:.0f}kg/ha"})

    return {
        "crop": crop,
        "acres": acres,
        "days_since_sowing": days_since_sowing,
        "water_deficit_mm": round(water_deficit_mm, 1),
        "irrigation_needed": irrigation_needed,
        "advice": advice,
        "generated_at": datetime.now().strftime("%d %b %Y %H:%M")
    }

def format_resource_report(result):
    lines = [f"💧 *Resource Management Report*\n📅 {result['generated_at']}\n"]
    for a in result["advice"]:
        emoji = "🔴" if a["priority"]=="HIGH" else "🟡" if a["priority"]=="MEDIUM" else "✅"
        lines.append(f"{emoji} *{a['type'].upper()}* [{a['priority']}]\n{a['kannada']}\n📋 {a['action']}\n")
    return "\n".join(lines)

if __name__ == "__main__":
    result = get_irrigation_advice("toor", 5, 60)
    print(format_resource_report(result))
