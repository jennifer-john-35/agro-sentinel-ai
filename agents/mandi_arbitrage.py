import requests
import pandas as pd
from geopy.distance import geodesic
import os
from dotenv import load_dotenv
from datetime import datetime

load_dotenv()

FARMER_LOCATION = (17.3297, 76.8343)
TRANSPORT_COST_PER_KM = 8

MANDIS = [
    {"name": "Kalaburagi", "lat": 17.3297, "lon": 76.8343},
    {"name": "Bidar",      "lat": 17.9104, "lon": 77.5199},
    {"name": "Raichur",    "lat": 16.2120, "lon": 77.3439},
    {"name": "Yadgir",     "lat": 16.7710, "lon": 77.1381},
    {"name": "Vijayapura", "lat": 16.8302, "lon": 75.7100},
    {"name": "Dharwad",    "lat": 15.4589, "lon": 75.0078},
    {"name": "Hubli",      "lat": 15.3647, "lon": 75.1240},
    {"name": "Bengaluru",  "lat": 12.9716, "lon": 77.5946},
]

def fetch_mandi_prices():
    try:
        url = (
            "https://api.data.gov.in/resource/9ef84268-d588-465a-a308-a864a43d0070"
            "?api-key=579b464db66ec23bdd000001cdd3946e44ce4aab825ef864fee3651"
            "&format=json&limit=50&filters[commodity]=Tur&filters[state]=Karnataka"
        )
        r = requests.get(url, timeout=10)
        data = r.json()
        if data.get("records"):
            prices = {}
            for record in data["records"]:
                mandi_name = record.get("market", "")
                price = float(record.get("modal_price", 0))
                if mandi_name and price > 0:
                    prices[mandi_name] = price
            if prices:
                return prices
    except Exception as e:
        print(f"Live API failed: {e}. Using simulated prices.")
    return {
        "Kalaburagi": 6200, "Bidar": 6350, "Raichur": 6150,
        "Yadgir": 6280, "Vijayapura": 6420, "Dharwad": 6500,
        "Hubli": 6480, "Bengaluru": 6600,
    }

def calculate_net_profit(mandi, price_per_quintal, quintals=10):
    mandi_coords = (mandi["lat"], mandi["lon"])
    distance_km = geodesic(FARMER_LOCATION, mandi_coords).km
    transport_cost = distance_km * TRANSPORT_COST_PER_KM * quintals
    gross = price_per_quintal * quintals
    net = gross - transport_cost
    return {
        "mandi": mandi["name"],
        "distance_km": round(distance_km, 1),
        "price_per_quintal": price_per_quintal,
        "transport_cost": round(transport_cost, 0),
        "gross_revenue": gross,
        "net_profit": round(net, 0),
    }

def get_best_mandi(quintals=10):
    print(f"Fetching mandi prices... ({datetime.now().strftime('%H:%M')})")
    prices = fetch_mandi_prices()
    results = []
    for mandi in MANDIS:
        price = prices.get(mandi["name"], 6200)
        results.append(calculate_net_profit(mandi, price, quintals))
    df = pd.DataFrame(results).sort_values("net_profit", ascending=False)
    best = df.iloc[0]
    message = f"""💰 *Mandi Arbitrage Report*
🕐 {datetime.now().strftime('%d %b %Y, %H:%M')}
📦 Quantity: {quintals} quintals Toor Dal

✅ *Best Mandi: {best['mandi']}*
   💵 Price: ₹{best['price_per_quintal']:,}/quintal
   🚛 Distance: {best['distance_km']} km
   🚚 Transport: ₹{best['transport_cost']:,}
   🏆 Net Profit: ₹{best['net_profit']:,}

📊 *All Mandis:*\n"""
    for _, row in df.iterrows():
        marker = "⭐" if row["mandi"] == best["mandi"] else "  "
        message += f"{marker} {row['mandi']}: ₹{row['price_per_quintal']:,} → Net ₹{row['net_profit']:,}\n"
    message += "\n_Agro-Sentinel AI | Updates every 6 hours_"
    print(message)
    return message, df

if __name__ == "__main__":
    get_best_mandi()
