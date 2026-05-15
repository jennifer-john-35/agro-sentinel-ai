# Agro-Sentinel AI
### Autonomous crop intelligence for rural Karnataka — C4K Hackathon

## 4 Agents
- **Sentinel** — Live weather risk alerts in Kannada via voice call
- **Vision** — WhatsApp leaf photo → disease diagnosis in Kannada
- **Yield Oracle** — NASA satellite data → yield prediction → bank PDF
- **Mandi Arbitrage** — Live prices across 8 mandis → best net profit via SMS

## Stack
Python 3.11 · FastAPI · LangChain · PyTorch · FAISS · Twilio · APScheduler

## Run
```bash
pip install -r requirements.txt
cp .env.example .env   # fill in your keys
uvicorn api.main:app --reload --port 8000
```

## Works on 2G + SMS. No app install needed.
