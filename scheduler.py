from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger
from agents.sentinel_agent import run_sentinel_check
from agents.mandi_arbitrage import get_best_mandi
from agents.yield_oracle import predict_yield, format_yield_report
from twilio.rest import Client
from dotenv import load_dotenv
import os
import logging

load_dotenv()
logging.basicConfig(level=logging.INFO)
log = logging.getLogger("scheduler")

TWILIO_SID   = os.getenv("TWILIO_ACCOUNT_SID")
TWILIO_TOKEN = os.getenv("TWILIO_AUTH_TOKEN")
TWILIO_FROM  = os.getenv("TWILIO_WHATSAPP_FROM")
DEMO_PHONE   = os.getenv("DEMO_PHONE", "whatsapp:+91XXXXXXXXXX")

client = Client(TWILIO_SID, TWILIO_TOKEN)

def job_sentinel():
    log.info("Running Sentinel job...")
    weather, risks = run_sentinel_check()
    if risks:
        for risk in risks:
            try:
                client.messages.create(
                    from_=TWILIO_FROM, to=DEMO_PHONE,
                    body=f"⚠️ AGRO-SENTINEL ALERT\n\n{risk['kannada']}\n\n{risk['message']}"
                )
                log.info(f"Alert sent: {risk['type']}")
            except Exception as e:
                log.error(f"Twilio error: {e}")

def job_mandi():
    log.info("Running Mandi job...")
    get_best_mandi()

def job_yield():
    log.info("Running Yield Oracle job...")
    result = predict_yield(acres=5)
    log.info(format_yield_report(result))

def start_scheduler():
    scheduler = BackgroundScheduler()
    scheduler.add_job(job_sentinel, IntervalTrigger(minutes=30), id="sentinel")
    scheduler.add_job(job_mandi,    IntervalTrigger(hours=6),    id="mandi")
    scheduler.add_job(job_yield,    IntervalTrigger(hours=12),   id="yield")
    scheduler.start()
    log.info("Scheduler started. Sentinel: 30min | Mandi: 6h | Yield: 12h")
    return scheduler
