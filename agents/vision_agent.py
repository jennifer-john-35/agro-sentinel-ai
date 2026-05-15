import torch
import torchvision.transforms as transforms
from torchvision import models
from PIL import Image
import requests
import os
import io
from dotenv import load_dotenv

load_dotenv()

DISEASE_CLASSES = {
    0: {"name": "Bacterial Blight", "kannada": "Bacterial Blight (ಬ್ಯಾಕ್ಟೀರಿಯಲ್ ಬ್ಲೈಟ್)", "remedy": "Spray Streptomycin 500ppm. Remove infected leaves immediately.", "remedy_kannada": "Streptomycin 500ppm spray maadi. Roga thagulida elebeku turant tegeyiri."},
    1: {"name": "Fusarium Wilt", "kannada": "Fusarium Wilt (ಫ್ಯೂಸೇರಿಯಂ ವಿಲ್ಟ್)", "remedy": "No cure. Uproot infected plant. Apply Trichoderma to soil.", "remedy_kannada": "Gida kelage Trichoderma haaki. Roga thagulida gida kelage turant."},
    2: {"name": "Fungal Blast", "kannada": "Fungal Blast (ಶಿಲೀಂಧ್ರ ಬ್ಲಾಸ್ಟ್)", "remedy": "Spray Carbendazim 1g/L immediately. Repeat after 7 days.", "remedy_kannada": "Carbendazim 1g/L turant spray maadi. 7 dina nantara matte maadi."},
    3: {"name": "Healthy", "kannada": "Aarogyakara (ಆರೋಗ್ಯಕರ)", "remedy": "No action needed. Crop is healthy.", "remedy_kannada": "Yaavude kriye bedale. Bele chennaagide."},
    4: {"name": "Leaf Spot", "kannada": "Leaf Spot (ಎಲೆ ಚುಕ್ಕೆ ರೋಗ)", "remedy": "Spray Mancozeb 2.5g/L. Improve drainage.", "remedy_kannada": "Mancozeb 2.5g/L spray maadi. Niru nikasana sudharisiri."},
    5: {"name": "Mosaic Virus", "kannada": "Mosaic Virus (ಮೊಸೈಕ್ ವೈರಸ್)", "remedy": "No cure. Control aphids with Imidacloprid. Remove infected plants.", "remedy_kannada": "Imidacloprid chilliri. Roga thagulida gida turant tegeyiri."},
    6: {"name": "Pod Borer", "kannada": "Pod Borer (ಕಾಯಿ ಕೊರಕ)", "remedy": "Spray Profenofos 2ml/L. Install pheromone traps.", "remedy_kannada": "Profenofos 2ml/L spray maadi. Pheromone bale haaki."},
    7: {"name": "Powdery Mildew", "kannada": "Powdery Mildew (ಪುಡಿ ತುಪ್ಪಟ ರೋಗ)", "remedy": "Spray Sulphur 3g/L or Hexaconazole 1ml/L.", "remedy_kannada": "Sulphur 3g/L spray maadi. Hexaconazole 1ml/L upayogisiri."},
    8: {"name": "Root Rot", "kannada": "Root Rot (ಬೇರು ಕೊಳೆ ರೋಗ)", "remedy": "Drench soil with Metalaxyl 2g/L. Reduce irrigation.", "remedy_kannada": "Metalaxyl 2g/L neerina jote beru hechi maadi. Niru kammi maadi."},
    9: {"name": "Sterility Mosaic", "kannada": "Sterility Mosaic (ಬಂಜೆತನ ಮೊಸೈಕ್)", "remedy": "No cure. Control mite vectors. Remove and burn infected plants.", "remedy_kannada": "Saguvugadidu. Roga thagulida gida sutta haki."},
}

def load_model():
    model = models.mobilenet_v2(weights=None)
    model.classifier[1] = torch.nn.Linear(model.last_channel, len(DISEASE_CLASSES))
    weights_path = "models/mobilenet_base.pt"
    if not os.path.exists(weights_path):
        weights_path = "models/plant_disease_cnn.pt"
    if os.path.exists(weights_path):
        try:
            state = torch.load(weights_path, map_location="cpu")
            model.load_state_dict(state, strict=False)
        except:
            pass
    model.eval()
    return model

def preprocess_image(image_input):
    transform = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
    ])
    if isinstance(image_input, bytes):
        img = Image.open(io.BytesIO(image_input)).convert("RGB")
    elif isinstance(image_input, str):
        img = Image.open(image_input).convert("RGB")
    else:
        img = image_input.convert("RGB")
    return transform(img).unsqueeze(0)

def get_rag_treatment(disease_name):
    try:
        from langchain_community.vectorstores import FAISS
        from langchain_huggingface import HuggingFaceEmbeddings
        faiss_path = "rag/faiss_index"
        if not os.path.exists(faiss_path):
            return None
        embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
        db = FAISS.load_local(faiss_path, embeddings, allow_dangerous_deserialization=True)
        docs = db.similarity_search(f"{disease_name} treatment toor dal", k=2)
        if docs:
            return docs[0].page_content[:300]
        return None
    except Exception as e:
        print(f"RAG lookup failed: {e}")
        return None

def diagnose_image(image_input):
    model = load_model()
    tensor = preprocess_image(image_input)
    with torch.no_grad():
        outputs = model(tensor)
        probs = torch.nn.functional.softmax(outputs[0], dim=0)
        confidence = float(probs.max()) * 100
        predicted_class = int(probs.argmax())
    disease_info = DISEASE_CLASSES.get(predicted_class, DISEASE_CLASSES[3])
    rag_context = get_rag_treatment(disease_info["name"])
    return {
        "disease": disease_info["name"],
        "disease_kannada": disease_info["kannada"],
        "confidence": round(confidence, 1),
        "remedy": disease_info["remedy"],
        "remedy_kannada": disease_info["remedy_kannada"],
        "rag_context": rag_context,
        "severity": "HIGH" if confidence > 80 else "MEDIUM" if confidence > 50 else "LOW"
    }

def format_whatsapp_reply(diagnosis):
    severity_emoji = "🔴" if diagnosis["severity"] == "HIGH" else "🟡"
    return f"""{severity_emoji} *Bele Roga Vivara* (Crop Disease Report)

🌿 *Roga:* {diagnosis['disease_kannada']}
📊 *Khanita:* {diagnosis['confidence']}%
⚠️ *Thatva:* {diagnosis['severity']}

💊 *Parihaara:*
{diagnosis['remedy_kannada']}

---
_Agro-Sentinel AI | C4K Hackathon_"""

if __name__ == "__main__":
    print("Testing Vision Agent...")
    test_img = Image.new("RGB", (224, 224), color=(34, 139, 34))
    result = diagnose_image(test_img)
    print(f"Disease: {result['disease']}")
    print(f"Confidence: {result['confidence']}%")
    print(format_whatsapp_reply(result))
