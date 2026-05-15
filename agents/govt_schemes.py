from datetime import datetime

SCHEMES = [
    {
        "id": "PM-KISAN",
        "name": "PM-KISAN Samman Nidhi",
        "ministry": "Ministry of Agriculture",
        "benefit": "₹6,000/year direct cash transfer in 3 installments",
        "benefit_amount": 6000,
        "eligibility": {"land_max_acres": 999, "crop": "any", "category": "any"},
        "documents": ["Aadhaar", "Bank passbook", "Land records (RTC)"],
        "apply_at": "pmkisan.gov.in or nearest CSC",
        "deadline": "Ongoing",
        "kannada": "ಪ್ರತಿ ವರ್ಷ ₹6,000 ನೇರ ಬ್ಯಾಂಕ್ ಖಾತೆಗೆ",
        "tags": ["cash", "all_farmers", "central"]
    },
    {
        "id": "PMFBY",
        "name": "Pradhan Mantri Fasal Bima Yojana",
        "ministry": "Ministry of Agriculture",
        "benefit": "Crop insurance — up to full sum insured on crop loss",
        "benefit_amount": 0,
        "eligibility": {"land_max_acres": 999, "crop": "any", "category": "any"},
        "documents": ["Aadhaar", "Bank passbook", "Land records", "Sowing certificate"],
        "apply_at": "Bank / Insurance company / CSC",
        "deadline": "Before sowing season",
        "kannada": "ಬೆಳೆ ನಷ್ಟದ ಸಂಪೂರ್ಣ ವಿಮೆ — ತುಂಬಾ ಕಡಿಮೆ ಪ್ರೀಮಿಯಂ",
        "tags": ["insurance", "all_farmers", "central"]
    },
    {
        "id": "KCC",
        "name": "Kisan Credit Card",
        "ministry": "NABARD / Banks",
        "benefit": "Up to ₹3 lakh credit at 4% interest for crop expenses",
        "benefit_amount": 300000,
        "eligibility": {"land_max_acres": 999, "crop": "any", "category": "any"},
        "documents": ["Aadhaar", "Land records", "Bank account"],
        "apply_at": "Any nationalized bank or cooperative bank",
        "deadline": "Ongoing",
        "kannada": "4% வட்டியில் ₹3 ಲಕ್ಷದವರೆಗೆ ಬೆಳೆ ಸಾಲ",
        "tags": ["loan", "all_farmers", "central"]
    },
    {
        "id": "RKVY",
        "name": "Rashtriya Krishi Vikas Yojana",
        "ministry": "Ministry of Agriculture",
        "benefit": "Subsidy on farm equipment, seeds, infrastructure up to 50%",
        "benefit_amount": 0,
        "eligibility": {"land_max_acres": 999, "crop": "any", "category": "any"},
        "documents": ["Aadhaar", "Land records", "Bank passbook"],
        "apply_at": "District Agriculture Office, Kalaburagi",
        "deadline": "Ongoing — apply before March",
        "kannada": "ಕೃಷಿ ಯಂತ್ರ, ಬೀಜ, ಮೂಲಸೌಕರ್ಯಕ್ಕೆ 50% ಸಹಾಯಧನ",
        "tags": ["subsidy", "equipment", "central"]
    },
    {
        "id": "KA-RYSS",
        "name": "Raita Yashasvi Scheme (Karnataka)",
        "ministry": "Karnataka Agriculture Dept",
        "benefit": "₹25,000 grant for small farmers for input costs",
        "benefit_amount": 25000,
        "eligibility": {"land_max_acres": 5, "crop": "any", "category": "small_marginal"},
        "documents": ["Aadhaar", "RTC", "Bank passbook", "Caste certificate if SC/ST"],
        "apply_at": "Raita Samparka Kendra or karnataka.gov.in",
        "deadline": "Check district office",
        "kannada": "ಸಣ್ಣ ರೈತರಿಗೆ ₹25,000 ಅನುದಾನ — Karnataka ಸರ್ಕಾರ",
        "tags": ["grant", "small_farmers", "karnataka"]
    },
    {
        "id": "KA-DRIP",
        "name": "Drip/Sprinkler Irrigation Subsidy (Karnataka)",
        "ministry": "Karnataka HMAC / Horticulture Dept",
        "benefit": "50-90% subsidy on drip irrigation installation",
        "benefit_amount": 0,
        "eligibility": {"land_max_acres": 999, "crop": "horticulture_pulse", "category": "any"},
        "documents": ["Aadhaar", "Land records", "Bank passbook", "Photo of field"],
        "apply_at": "Horticulture Department, Kalaburagi",
        "deadline": "Apply before installation",
        "kannada": "ತುಪ್ಪಳ ನೀರಾವರಿಗೆ 50-90% ಸಹಾಯಧನ",
        "tags": ["subsidy", "irrigation", "karnataka"]
    },
    {
        "id": "KA-TOOR",
        "name": "Toor Dal MSP Procurement (Karnataka)",
        "ministry": "Karnataka Food & Civil Supplies",
        "benefit": f"Government buys Toor Dal at MSP ₹7,000/quintal — guaranteed price",
        "benefit_amount": 7000,
        "eligibility": {"land_max_acres": 999, "crop": "toor", "category": "any"},
        "documents": ["Aadhaar", "Land records", "Crop loan passbook"],
        "apply_at": "NAFED / Local APMC office",
        "deadline": "Post-harvest season (Nov-Feb)",
        "kannada": "ತೊಗರಿ ₹7,000/ಕ್ವಿಂಟಲ್ ಖಾತರಿ ಬೆಲೆಗೆ ಸರ್ಕಾರ ಖರೀದಿ",
        "tags": ["msp", "toor", "karnataka"]
    },
    {
        "id": "SOIL-HEALTH",
        "name": "Soil Health Card Scheme",
        "ministry": "Ministry of Agriculture",
        "benefit": "Free soil testing + personalized fertilizer recommendation card",
        "benefit_amount": 0,
        "eligibility": {"land_max_acres": 999, "crop": "any", "category": "any"},
        "documents": ["Aadhaar", "Land details"],
        "apply_at": "Nearest Krishi Vigyan Kendra (KVK) or soil testing lab",
        "deadline": "Ongoing",
        "kannada": "ಉಚಿತ ಮಣ್ಣು ಪರೀಕ್ಷೆ ಮತ್ತು ಗೊಬ್ಬರ ಸಲಹೆ ಚೀಟಿ",
        "tags": ["free", "soil", "all_farmers", "central"]
    },
]

def match_schemes(crop="toor", acres=5, category="any"):
    matched = []
    for scheme in SCHEMES:
        elig = scheme["eligibility"]
        
        if elig["land_max_acres"] < acres and elig["category"] != "any":
            continue
        
        crop_match = (
            elig["crop"] == "any" or
            elig["crop"] == crop or
            (elig["crop"] == "horticulture_pulse" and crop in ["toor","soybean"])
        )
        
        category_match = (
            elig["category"] == "any" or
            elig["category"] == category or
            (elig["category"] == "small_marginal" and acres <= 5)
        )
        
        if crop_match and category_match:
            matched.append(scheme)
    
    return matched

def format_schemes_whatsapp(schemes, crop="toor"):
    if not schemes:
        return "No matching schemes found."
    
    total_benefit = sum(s["benefit_amount"] for s in schemes if s["benefit_amount"] > 0)
    
    msg = f"🏛️ *Government Schemes for You*\n"
    msg += f"Crop: {crop.title()} | {len(schemes)} schemes matched\n"
    if total_benefit > 0:
        msg += f"💰 Direct benefit: ₹{total_benefit:,}+\n\n"
    
    for s in schemes:
        msg += f"✅ *{s['name']}*\n"
        msg += f"   {s['kannada']}\n"
        msg += f"   📋 Apply: {s['apply_at']}\n\n"
    
    msg += "_Agro-Sentinel AI | Type 'schemes' anytime for updates_"
    return msg

def get_schemes_summary():
    return {
        "total_schemes": len(SCHEMES),
        "schemes": SCHEMES,
        "last_updated": datetime.now().strftime("%d %b %Y")
    }

if __name__ == "__main__":
    schemes = match_schemes(crop="toor", acres=5)
    print(format_schemes_whatsapp(schemes, "toor"))
    print(f"\nTotal matched: {len(schemes)}")
