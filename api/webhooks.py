from fastapi import APIRouter, Form, Request
from twilio.rest import Client
from twilio.twiml.messaging_response import MessagingResponse
import requests
import os
import json
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()
router = APIRouter()

TWILIO_SID   = os.getenv("TWILIO_ACCOUNT_SID")
TWILIO_TOKEN = os.getenv("TWILIO_AUTH_TOKEN")
TWILIO_FROM  = os.getenv("TWILIO_WHATSAPP_FROM")
client = Client(TWILIO_SID, TWILIO_TOKEN)

FARMERS_FILE = "registered_farmers.json"

def load_farmers():
    if os.path.exists(FARMERS_FILE):
        with open(FARMERS_FILE, "r") as f:
            return json.load(f)
    return {}

def save_farmers(farmers):
    with open(FARMERS_FILE, "w") as f:
        json.dump(farmers, f, indent=2)

def broadcast_alert(message, crop_filter=None):
    farmers = load_farmers()
    sent = 0
    failed = 0
    for phone, data in farmers.items():
        if crop_filter and data.get("crop","").lower() != crop_filter.lower():
            continue
        try:
            client.messages.create(
                from_=TWILIO_FROM,
                to=phone,
                body=message
            )
            sent += 1
        except Exception as e:
            print(f"Failed to send to {phone}: {e}")
            failed += 1
    return {"sent": sent, "failed": failed}

HELP_MESSAGE = """🌾 *Agro-Sentinel AI — Menu*

📸 Send *photo* → Disease diagnosis
💧 Type *water* → Irrigation advisory
💰 Type *mandi* → Best market price
🛒 Type *market* → Farmer marketplace
🏛️ Type *schemes* → Govt schemes for you
🌾 Type *yield* → Yield prediction
📋 Type *list [crop] [qty] [price]* → Sell your crop
❓ Type *help* → This menu

_Works on 2G · No app needed · Agro-Sentinel AI_"""

@router.post("/webhook/whatsapp")
async def whatsapp_webhook(
    request: Request,
    From: str = Form(...),
    Body: str = Form(""),
    NumMedia: int = Form(0),
    MediaUrl0: str = Form(None),
    MediaContentType0: str = Form(None),
):
    phone = From
    message = Body.strip().lower()
    response = MessagingResponse()
    farmers = load_farmers()

    # ── REGISTRATION ─────────────────────────────────────────
    if any(w in message for w in ["namaste","hello","hi","start"]):
        farmers[phone] = {
            "phone": phone,
            "crop": "toor",
            "acres": 5,
            "district": "kalaburagi",
            "registered_at": datetime.now().isoformat()
        }
        save_farmers(farmers)
        response.message(
            "🌾 *Namaskara! Agro-Sentinel ge Swaagata!*\n"
            "ನಿಮ್ಮ ಬೆಳೆ AI ಸಹಾಯಕ ಸಿದ್ಧವಾಗಿದೆ.\n\n"
            + HELP_MESSAGE
        )
        return str(response)

    # ── HELP ─────────────────────────────────────────────────
    if message in ["help","menu","?"]:
        response.message(HELP_MESSAGE)
        return str(response)

    # ── IMAGE → DISEASE DIAGNOSIS ────────────────────────────
    if NumMedia > 0 and MediaUrl0:
        try:
            img_response = requests.get(
                MediaUrl0,
                auth=(TWILIO_SID, TWILIO_TOKEN),
                timeout=15
            )
            img_bytes = img_response.content
            from agents.vision_agent import diagnose_image, format_whatsapp_reply, is_plant_image

            if not is_plant_image(img_bytes):
                response.message(
                    "🚫 *No plant detected*\n\n"
                    "Please send a clear LEAF photo.\n"
                    "ದಯವಿಟ್ಟು ಎಲೆಯ ಫೋಟೋ ಕಳಿಸಿ.\n\n"
                    "📸 Tips: Good light · Full leaf · Close-up"
                )
                return str(response)

            diagnosis = diagnose_image(img_bytes)
            reply = format_whatsapp_reply(diagnosis)
            client.messages.create(from_=TWILIO_FROM, to=phone, body=reply)

            # Auto-broadcast if HIGH risk detected
            if diagnosis.get("severity") == "HIGH":
                disease = diagnosis.get("disease","Unknown")
                remedy  = diagnosis.get("remedy","")
                broadcast_msg = (
                    f"⚠️ *Community Alert — {disease} Detected*\n\n"
                    f"A farmer in your area reported {disease}.\n"
                    f"Action: {remedy}\n\n"
                    f"Check your crops immediately.\n"
                    f"_Agro-Sentinel AI Community Alert_"
                )
                broadcast_alert(broadcast_msg, crop_filter=farmers.get(phone,{}).get("crop","toor"))

        except Exception as e:
            response.message("Analysis failed. Please try again.\nType 'help' for menu.")
        return str(response)

    # ── WATER / IRRIGATION ───────────────────────────────────
    if any(w in message for w in ["water","irrigation","niru"]):
        try:
            from agents.resource_manager import get_irrigation_advice, format_resource_report
            farmer = farmers.get(phone, {})
            result = get_irrigation_advice(
                farmer.get("crop","toor"),
                farmer.get("acres", 5), 60
            )
            response.message(format_resource_report(result))
        except Exception as e:
            response.message("Resource check failed. Try again.")
        return str(response)

    # ── MANDI PRICES ─────────────────────────────────────────
    if any(w in message for w in ["mandi","price","bazar"]):
        try:
            from agents.mandi_arbitrage import get_best_mandi
            result, _ = get_best_mandi()
            response.message(result)
        except Exception as e:
            response.message("Mandi fetch failed. Try again.")
        return str(response)

    # ── MARKETPLACE ──────────────────────────────────────────
    if any(w in message for w in ["market","marketplace","sell","buy"]):
        try:
            from agents.marketplace import search_listings, format_marketplace_whatsapp
            farmer = farmers.get(phone, {})
            listings = search_listings(crop=farmer.get("crop"))
            response.message(format_marketplace_whatsapp(listings, farmer.get("crop")))
        except Exception as e:
            response.message("Marketplace unavailable. Try again.")
        return str(response)

    # ── LIST CROP: "list toor 50 6400" ───────────────────────
    if message.startswith("list "):
        try:
            parts = message.split()
            if len(parts) >= 4:
                from agents.marketplace import add_listing
                listing = add_listing(
                    farmer_name="Farmer",
                    phone=phone.replace("whatsapp:",""),
                    village=farmers.get(phone,{}).get("district","Kalaburagi"),
                    crop=parts[1].title(),
                    quantity=int(parts[2]),
                    price=int(parts[3])
                )
                response.message(
                    f"✅ *Listing Created!*\n\n"
                    f"🌾 {listing['crop']} · {listing['quantity']}Q · ₹{listing['price']:,}/Q\n"
                    f"🆔 ID: {listing['id']}\n"
                    f"📅 Expires: {listing['expires']}\n\n"
                    f"_Buyers will contact you directly._"
                )
            else:
                response.message("Format: LIST [crop] [qty] [price]\nExample: LIST Toor 50 6400")
        except:
            response.message("Could not create listing. Format: LIST Toor 50 6400")
        return str(response)

    # ── GOVT SCHEMES ─────────────────────────────────────────
    if any(w in message for w in ["scheme","schemes","yojana","govt","subsidy","government"]):
        try:
            from agents.govt_schemes import match_schemes, format_schemes_whatsapp
            farmer = farmers.get(phone, {})
            schemes = match_schemes(
                crop=farmer.get("crop","toor"),
                acres=farmer.get("acres", 5)
            )
            response.message(format_schemes_whatsapp(schemes, farmer.get("crop","toor")))
        except Exception as e:
            response.message(f"Scheme lookup failed: {str(e)[:80]}")
        return str(response)

    # ── YIELD ────────────────────────────────────────────────
    if any(w in message for w in ["yield","harvest","production"]):
        try:
            from agents.yield_oracle import predict_yield, format_yield_report
            farmer = farmers.get(phone, {})
            result = predict_yield(acres=farmer.get("acres",5))
            response.message(format_yield_report(result))
        except Exception as e:
            response.message("Yield prediction failed. Try again.")
        return str(response)

    # ── DEFAULT ──────────────────────────────────────────────
    response.message(
        "🌾 Type *help* for all features.\n"
        "ಎಲ್ಲಾ ವೈಶಿಷ್ಟ್ಯಗಳಿಗೆ *help* ಟೈಪ್ ಮಾಡಿ."
    )
    return str(response)