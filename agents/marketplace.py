import json
import os
from datetime import datetime, timedelta
import random

# Simple file-based marketplace (replace with PostgreSQL in production)
MARKETPLACE_FILE = "marketplace_listings.json"

def load_listings():
    if os.path.exists(MARKETPLACE_FILE):
        with open(MARKETPLACE_FILE, "r") as f:
            return json.load(f)
    # Seed with sample listings
    return [
        {"id":"L001","farmer":"Ramesh K","phone":"+91 98441 XXXXX","village":"Sedam","crop":"Toor Dal","quantity":50,"price":6400,"unit":"quintal","quality":"FAQ","listed_at":"2026-05-14","expires":"2026-05-21","status":"active"},
        {"id":"L002","farmer":"Suresh P","phone":"+91 97312 XXXXX","village":"Chittapur","crop":"Cotton","quantity":20,"price":6800,"unit":"quintal","quality":"Grade A","listed_at":"2026-05-13","expires":"2026-05-20","status":"active"},
        {"id":"L003","farmer":"Basavaraj M","phone":"+91 99001 XXXXX","village":"Afzalpur","crop":"Soybean","quantity":30,"price":4900,"unit":"quintal","quality":"FAQ","listed_at":"2026-05-12","expires":"2026-05-19","status":"active"},
        {"id":"L004","farmer":"Mallamma S","phone":"+91 98765 XXXXX","village":"Jewargi","crop":"Toor Dal","quantity":15,"price":6200,"unit":"quintal","quality":"Grade B","listed_at":"2026-05-11","expires":"2026-05-18","status":"active"},
        {"id":"L005","farmer":"Venkatesh R","phone":"+91 96543 XXXXX","village":"Kalaburagi","crop":"Maize","quantity":80,"price":2100,"unit":"quintal","quality":"FAQ","listed_at":"2026-05-10","expires":"2026-05-17","status":"active"},
    ]

def save_listings(listings):
    with open(MARKETPLACE_FILE, "w") as f:
        json.dump(listings, f, indent=2)

def add_listing(farmer_name, phone, village, crop, quantity, price, quality="FAQ"):
    listings = load_listings()
    new_id = f"L{str(len(listings)+1).zfill(3)}"
    listing = {
        "id": new_id,
        "farmer": farmer_name,
        "phone": phone,
        "village": village,
        "crop": crop,
        "quantity": quantity,
        "price": price,
        "unit": "quintal",
        "quality": quality,
        "listed_at": datetime.now().strftime("%Y-%m-%d"),
        "expires": (datetime.now() + timedelta(days=7)).strftime("%Y-%m-%d"),
        "status": "active"
    }
    listings.append(listing)
    save_listings(listings)
    return listing

def search_listings(crop=None, max_price=None, village=None):
    listings = load_listings()
    results = [l for l in listings if l["status"] == "active"]
    if crop:
        results = [l for l in results if crop.lower() in l["crop"].lower()]
    if max_price:
        results = [l for l in results if l["price"] <= max_price]
    if village:
        results = [l for l in results if village.lower() in l["village"].lower()]
    return sorted(results, key=lambda x: x["price"])

def format_marketplace_whatsapp(listings, crop=None):
    if not listings:
        return "🛒 No listings found. Be the first to list your crop!\nType: LIST [crop] [qty] [price]"
    
    header = f"🛒 *Farmer Marketplace*"
    if crop:
        header += f" · {crop}"
    header += f"\n{len(listings)} listings found\n\n"
    
    items = []
    for l in listings[:5]:
        items.append(
            f"📦 *{l['crop']}* — {l['quantity']}Q @ ₹{l['price']:,}/Q\n"
            f"   👨‍🌾 {l['farmer']} · {l['village']}\n"
            f"   ✅ {l['quality']} · 📞 {l['phone']}"
        )
    
    footer = "\n\n_Direct farmer-to-buyer. No middleman._\n_To list: Type LIST [crop] [qty] [price]_"
    return header + "\n\n".join(items) + footer

def get_market_summary():
    listings = load_listings()
    active = [l for l in listings if l["status"] == "active"]
    crops = {}
    for l in active:
        c = l["crop"]
        if c not in crops:
            crops[c] = {"count":0,"min":999999,"max":0,"total":0}
        crops[c]["count"] += 1
        crops[c]["min"] = min(crops[c]["min"], l["price"])
        crops[c]["max"] = max(crops[c]["max"], l["price"])
        crops[c]["total"] += l["price"]
    return {"total_listings": len(active), "crops": crops, "listings": active}

if __name__ == "__main__":
    listings = search_listings(crop="Toor Dal")
    print(format_marketplace_whatsapp(listings, "Toor Dal"))
