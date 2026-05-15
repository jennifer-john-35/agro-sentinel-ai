from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from dotenv import load_dotenv
from api.webhooks import router as webhook_router
from scheduler import start_scheduler
from agents.sentinel_agent import run_sentinel_check, get_weather
from agents.mandi_arbitrage import get_best_mandi
from agents.yield_oracle import predict_yield
from agents.resource_manager import get_irrigation_advice
from agents.marketplace import get_market_summary, search_listings
from agents.govt_schemes import match_schemes, get_schemes_summary
import os

load_dotenv()
app = FastAPI(title="Agro-Sentinel API")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
app.include_router(webhook_router)
app.mount("/frontend", StaticFiles(directory="frontend"), name="frontend")

scheduler = start_scheduler()

@app.get("/")
def root():
    return {"status": "Agro-Sentinel live", "version": "2.0", "objectives": 6}

@app.get("/api/weather")
def weather():
    return get_weather()

@app.get("/api/sentinel")
def sentinel():
    weather_data, risks = run_sentinel_check()
    return {"weather": weather_data, "risks": risks}

@app.get("/api/mandi")
def mandi(quintals: int = 10):
    msg, df = get_best_mandi(quintals)
    return df.to_dict(orient="records")

@app.get("/api/yield")
def yield_prediction(acres: float = 5):
    return predict_yield(acres)

@app.get("/api/resource")
def resource(crop: str = "toor", acres: float = 5, days: int = 60):
    return get_irrigation_advice(crop, acres, days)

@app.get("/api/marketplace")
def marketplace(crop: str = None):
    summary = get_market_summary()
    if crop:
        summary["filtered"] = search_listings(crop=crop)
    return summary

@app.get("/api/schemes")
def schemes(crop: str = "toor", acres: float = 5):
    matched = match_schemes(crop=crop, acres=acres)
    return {"matched": len(matched), "schemes": matched}

@app.get("/api/dashboard")
def dashboard_data(crop: str = "toor", acres: float = 5):
    weather_data, risks = run_sentinel_check()
    yield_result        = predict_yield(acres=acres)
    msg, mandi_df       = get_best_mandi()
    resource_result     = get_irrigation_advice(crop, acres)
    market_summary      = get_market_summary()
    matched_schemes     = match_schemes(crop=crop, acres=acres)
    return {
        "weather":  weather_data,
        "risks":    risks,
        "yield":    yield_result,
        "mandi":    mandi_df.to_dict(orient="records"),
        "resource": resource_result,
        "marketplace": {"total": market_summary["total_listings"]},
        "schemes":  {"count": len(matched_schemes), "schemes": matched_schemes[:3]},
    }
from api.webhooks import broadcast_alert, load_farmers

@app.post("/api/broadcast")
def broadcast(message: str, crop: str = None):
    result = broadcast_alert(message, crop_filter=crop)
    return result

@app.get("/api/farmers")
def get_farmers():
    farmers = load_farmers()
    return {"total": len(farmers), "farmers": list(farmers.values())}