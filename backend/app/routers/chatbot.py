from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, List
import re
import os
import httpx
from dotenv import load_dotenv
import google.generativeai as genai

# Load environment variables from .env file (explicit path)
backend_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
env_path = os.path.join(backend_dir, '.env')
load_dotenv(env_path)

router = APIRouter()

# API Keys - Loaded from .env file (disabled - using local knowledge base only)
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
AI_MODEL_PROVIDER = os.getenv("AI_MODEL_PROVIDER", "gemini")
USE_AI_API = False  # Disabled - using local knowledge base only

# Configure Gemini API if available (disabled)
gemini_model = None

class ChatRequest(BaseModel):
    message: str
    language: str = "en"
    farmer_id: Optional[str] = None
    conversation_history: Optional[List[dict]] = []

class ChatResponse(BaseModel):
    response: str
    language: str
    suggestions: list
    source: str = "local"

# Comprehensive South Asian aquaculture knowledge base
SOUTH_ASIAN_AQUACULTURE_KNOWLEDGE = """
You are an expert aquaculture advisor for South Asian fish farmers (India, Bangladesh, Pakistan, Sri Lanka, Nepal). Provide practical, actionable advice.

South Asian Fish Species:
- Indian Major Carps: Rohu (Labeo rohita), Catla (Catla catla), Mrigal (Cirrhinus cirrhosus)
- Common Carp: Cyprinus carpio
- Catfish: Magur (Clarias batrachus), Singhi (Heteropneustes fossilis)
- Tilapia: Oreochromis mossambicus
- Pangasius: Pangasius pangasius

Fish Diseases in South Asia:
- White Spot Disease (Ich): Small white spots, rapid breathing, rubbing against objects. Treatment: Raise temperature to 30°C for 3-5 days, add salt (2-3 ppt), use methylene blue or formalin
- Tail Rot/Fin Rot: Frayed fins, red edges. Treatment: Improve water quality, add antibiotics (oxytetracycline), salt bath
- Dropsy: Swollen abdomen, scales standing out. Treatment: Isolate fish, add salt (5 ppt), antibiotics, reduce feeding
- Red Disease: Red sores on body. Treatment: Antibiotics (oxytetracycline), improve water quality
- Fungal Infection: Cotton-like growth. Treatment: Potassium permanganate (2 ppm), malachite green
- Bacterial Gill Disease: Swollen gills, gasping. Treatment: Improve aeration, antibiotics
- Argulus (Fish Louse): Visible parasites. Treatment: Potassium permanganate bath, remove manually

South Asian Feeding Plans:
- Rohu/Catla: 2-3% body weight daily, split into 2-3 feedings
- Fry Stage: 5-10% body weight, 4-5 times daily
- Fingerling: 3-5% body weight, 3 times daily  
- Adult: 2-3% body weight, 2 times daily
- Winter (Nov-Feb): Reduce feeding by 50%
- Summer (Mar-Jun): Normal feeding
- Monsoon (Jul-Oct): Reduce feeding if water turbid
- Feed Types: Rice bran, mustard oil cake, groundnut cake, soybean meal, fish meal

Water Quality for South Asian Ponds:
- Temperature: 25-32°C (optimal for carps)
- pH: 6.5-8.5 (critical range)
- Dissolved Oxygen: Above 5 mg/L (critical below 3 mg/L)
- Ammonia: 0 ppm (toxic above 0.5 ppm)
- Nitrite: Below 0.1 ppm
- Alkalinity: 50-150 mg/L
- Hardness: 50-150 mg/L
- Turbidity: Below 50 NTU

Pond Management:
- Stocking Density: 3,000-6,000 fish/acre for carps
- Pond Depth: 1.5-2.5 meters
- Aeration: Essential during summer, use aerators or water circulation
- Liming: 200-300 kg lime per acre before stocking
- Fertilization: Organic manure (cow dung 5000 kg/acre) + inorganic fertilizers

Seasonal Considerations:
- Summer (Mar-Jun): High oxygen demand, risk of low DO, increase aeration
- Monsoon (Jul-Oct): Risk of flooding, water quality issues, reduce feeding
- Winter (Nov-Feb): Reduced metabolism, reduce feeding, risk of disease

Always:
- Keep responses concise (2-3 paragraphs max)
- Use simple, farmer-friendly language
- Mention when to consult local fisheries department
- Consider local context and climate
- Provide immediate actionable steps first
"""

# Comprehensive knowledge base with all 6 languages
KNOWLEDGE_BASE = {
    "en": {
        "fish_dying": "Fish may be dying due to:\n1. Poor water quality - Check pH (6.5-8.5), ammonia (should be 0), oxygen (above 5 mg/L)\n2. Disease outbreak - Look for white spots (Ich), fin rot, dropsy, red sores, argulus\n3. Overfeeding - Reduces water quality\n4. Seasonal stress - Summer heat or winter cold\n5. Oxygen depletion - Especially early morning\n\nImmediate action: Test water parameters, reduce feeding by 30%, isolate sick fish, add aeration, remove dead fish immediately.",
        "feeding": "South Asian Feeding Guide:\n• Feed ingredients: Rice bran, wheat bran, mustard oil cake, groundnut cake, soybean meal, fish meal\n• Traditional ratio: Rice bran with oil cake at 3-4:1 ratio\n• Fry (1-2 cm): 5-10% body weight, 4-5 times daily\n• Fingerling (2-10 cm): 3-5% body weight, 3 times daily\n• Adult (>10 cm): 2-3% body weight, 2-3 times daily\n• Winter (Nov-Feb): Reduce feeding by 50%\n• Monsoon: Reduce if water turbid\n• Timings: 8-9 AM, 1-2 PM, 4-5 PM\n• Feeding rate: About 20 kg per station in traditional mash feeding",
        "water_quality": "South Asian Water Quality:\n• Temperature: 25-32°C optimal for carps (28-30°C best)\n• pH: 6.5-8.5 (optimal 7.0-8.0)\n• Dissolved Oxygen: Above 5 mg/L (critical below 3 mg/L)\n• Ammonia: 0 ppm (toxic above 0.5 ppm)\n• Nitrite: Below 0.1 ppm\n• Alkalinity: 50-150 mg/L\n• Hardness: 50-150 mg/L\n• Summer: High oxygen demand, increase aeration 8-12 hours\n• Monsoon: Risk of flooding, reduce feeding\n• Test weekly for pH and oxygen",
        "disease": "South Asian Fish Diseases:\n• White Spot (Ich): Protozoan parasite, raise temp to 30°C for 3-5 days, salt (2-3 ppt), methylene blue\n• Tail Rot/Fin Rot: Bloody streaks on body/fins, ulcers, falling off of fins. Improve water quality, oxytetracycline 50mg/kg feed\n• Dropsy: Swollen abdomen, scales standing out. Isolate fish, salt (5 ppt), oxytetracycline 20mg/kg feed\n• Red Disease (Aeromonas): Red sores, hemorrhages. Oxytetracycline 50mg/kg feed, improve water quality\n• Fungus (Saprolegniasis): Cotton-like white growth. Malachite green 0.1 ppm, potassium permanganate 2 ppm\n• Argulus (Fish Louse): Visible parasites, fish rubbing. Potassium permanganate bath, remove manually\n• Gill Flukes: Swollen gills, gasping. Formalin 25 ppm, improve aeration\n• EUS (Epizootic Ulcerative Syndrome): Red spot disease, fungal granulomatosis. Common in Indian aquaculture\n\nPrevention: Quarantine new fish, maintain water quality, avoid overcrowding, reduce stress",
        "rohu": "Rohu (Labeo rohita) - Indian Major Carp:\n• Type: Bottom feeder, column feeder, omnivorous\n• Growth: 700-800 g in one year, 35-45 cm total length\n• Temperature: 25-32°C optimal (eurythermal, doesn't thrive below 14°C)\n• Stocking: 20-30% of total stock in polyculture\n• Behavior: Fry and fingerlings exhibit schooling for feeding\n• Fast growing species in suitable conditions\n• Popular in South Asian cuisine, high market demand\n• Best for: Mixed carp culture, good growth rate",
        "catla": "Catla (Catla catla) - Indian Major Carp:\n• Type: Surface feeder, planktivorous, herbivorous\n• Growth: 1-2 kg market size in 12 months, can grow up to 20 kg\n• Preferred feed: Aquatic plants, algae, supplementary feed\n• Temperature: 25-32°C optimal (grows best at this range)\n• Stocking: 30-40% of total stock in polyculture\n• Spawning: Monsoon season when water levels rise\n• Habitat: Slow-moving and standing water in Indian subcontinent\n• Market: Consumers prefer 1-2 kg, sold fresh locally and regionally\n• Polyculture: Best grown with Rohu and Mrigal",
        "mrigal": "Mrigal (Cirrhinus cirrhosus) - Indian Major Carp:\n• Type: Bottom feeder, detritivorous\n• Growth: 0.8-1.2 kg in 12 months\n• Preferred feed: Organic manure, rice bran\n• Stocking: 15-20% of total stock\n• Temperature: 25-32°C optimal\n• Harvest: 10-12 months for market size\n• Best for: Bottom feeding, pond cleaning",
        "stocking": "Stocking Density Guidelines:\n• Extensive: 1,000-2,000 fish/acre\n• Semi-intensive: 3,000-6,000 fish/acre (recommended)\n• Intensive: 8,000-15,000 fish/acre (with aeration)\n• Pond depth: 1.5-2.5 meters\n• Recommended ratio: Rohu 30%, Catla 30%, Mrigal 20%, Others 20%\n• Pre-stocking: Lime 200-300 kg/acre, fertilize 15-20 days before",
        "summer": "Summer Management (March-June):\n• High oxygen demand, low DO levels\n• Increase aeration to 8-12 hours daily\n• Monitor water temperature daily (optimal 28-30°C)\n• Feed in early morning and late evening\n• Risk of thermal stress above 35°C\n• Water exchange: 10-20% weekly\n• Watch for disease outbreaks",
        "monsoon": "Monsoon Management (July-October):\n• Risk of flooding and overflow\n• Water quality deterioration\n• Reduce feeding if water turbid\n• Strengthen pond embankments\n• Watch for disease outbreaks\n• Maintain water depth\n• Avoid overfeeding",
        "winter": "Winter Management (November-February):\n• Reduced fish metabolism\n• Slow growth rate\n• Reduce feeding by 50%\n• Risk of fungal diseases\n• Maintain water depth (deeper = warmer)\n• Aeration: 2-4 hours daily\n• Best time for partial harvest",
        "harvest": "Harvesting Guidelines:\n• Rohu/Catla: 12-15 months (1-1.5 kg)\n• Mrigal: 10-12 months (0.8-1.2 kg)\n• Common Carp: 8-10 months (1-1.5 kg)\n• Best time: Early morning, cool weather\n• Methods: Partial harvest (netting) or complete harvest (draining)\n• Stop feeding 24 hours before harvest\n• Use proper nets to avoid injury",
        "pond_prep": "Pond Preparation Guide:\n• Dry pond for 2-3 weeks to kill pests\n• Remove silt and mud (5-10 cm deep)\n• Apply lime: 200-300 kg per acre\n• Fill with water 15-20 days before stocking\n• Add organic manure: 5000 kg cow dung per acre\n• Test water quality before stocking\n• Ideal depth: 1.5-2.5 meters",
        "fish_selection": "Fish Selection Guide:\n• For beginners: Rohu, Catla, Mrigal (Indian Major Carps)\n• Fast growth: Catla, Pangasius\n• Hardy species: Common Carp, Tilapia\n• Market demand: Rohu (high), Catla (high), Mrigal (medium)\n• Polyculture ratio: Rohu 30%, Catla 30%, Mrigal 20%, Others 20%\n• Consider local climate and water availability",
        "market_prices": "Market Price Guide:\n• Prices vary by season and location\n• Best prices: Festivals and winter season\n• Local markets: Better prices than middlemen\n• Size matters: 1-1.5 kg gets best price\n• Fresh fish sells at premium\n• Contact local fisheries department for current rates\n• Consider direct sales to restaurants/hotels",
        "equipment": "Essential Equipment:\n• Aerator: Required for summer (₹15,000-25,000)\n• Nets: Cast net, seine net (₹5,000-10,000)\n• Water testing kit: pH, oxygen (₹2,000-5,000)\n• Feed storage: Air-tight containers (₹1,000-2,000)\n• Thermometer: Digital (₹500-1,000)\n• Weighing scale: For fish (₹2,000-3,000)\n• Basic first aid: Salt, lime, medicines",
        "schemes": "Government Support:\n• PMMSY: Pradhan Mantri Matsya Sampada Yojana - Subsidy up to 40%\n• State fisheries schemes: Vary by state\n• Bank loans: KCC (Kisan Credit Card) for fish farming\n• Insurance: Fish crop insurance available\n• Training: Free training at fisheries department\n• Contact local fisheries officer for details",
        "default": "Hello! I'm your South Asian Fish Farming Assistant. I can help with:\n• Fish species (Rohu, Catla, Mrigal, etc.)\n• Fish diseases and treatments\n• Feeding plans and schedules\n• Water quality management\n• Seasonal management\n• Stocking and harvesting\n• Pond preparation\n• Equipment needs\n• Government schemes\n\nAsk me anything about your fish pond!"
    },
    "kn": {
        "fish_dying": "ಮೀನು ಸಾಯುತ್ತಿದೆ ಎಂದರೆ ಇವು ಕಾರಣ:\n1. ನೀರಿನ ಗುಣಮಟ್ಟ ಕೆಟ್ಟಾಗಿದೆ - pH 6.5-8.5 ಇರಲಿ, ಅಮೋನಿಯಾ 0 ಇರಲಿ, ಆಕ್ಸಿಜನ್ 5 ಗಿಂತ ಹೆಚ್ಚು ಇರಲಿ\n2. ರೋಗ ಹರಡಿದೆ - ಬಿಳಿ ಕಲೆ, ಫಿನ್ ರೋಟ್, ಉಬ್ಬಿದ ಹೊಟ್ಟೆ ನೋಡಿ\n3. ಹೆಚ್ಚು ತಿನಿಸುವಿಕೆ - ನೀರು ಕೆಟ್ಟಾಗುತ್ತೆ\n4. ಬೇಸಿಗೆ ಬಿಸಿಲಿ ಅಥವಾ ಚಳಿಗಾಲದಲ್ಲಿ ಒತ್ತಡ\n5. ಆಕ್ಸಿಜನ್ ಕಡಿಮೆ - ಬೆಳಿಗೆ ಹೆಚ್ಚು ಸಾಯುತ್ತವೆ\n\nತಕ್ಷಣ ಮಾಡಬೇಕಾದ್ದು: ನೀರಿನ ಪರೀಕ್ಷೆ ಮಾಡಿ, ಆಹಾರ 30% ಕಡಿಮೆ ಮಾಡಿ, ಅನಾರೋಗ್ಯ ಮೀನನ್ನು ಬೇರೆ ಇಟ್ಟು, ಏರೇಟರ್ ಹಾಕಿ, ಸತ್ತ ಮೀನನ್ನು ತಕ್ಷಣ ತೆಗೆದುಹಾಕಿ.",
        "feeding": "ಮೀನಿಗೆ ಆಹಾರ ಕೊಡುವ ಬಗ್ಗೆ:\n• ಆಹಾರ ಪದಾರ್ಥಗಳು: ಅಕ್ಕಿ ಹೊಟ್ಟು, ಗೋಧಿ ಹೊಟ್ಟು, ಅರಿಷಿನ ಎಣ್ಣೆ ಕೇಕ್, ನೆಲಗಡಲೆ ಕೇಕ್, ಸೋಯಾಬೀನ್, ಮೀನು ಹಿಟ್ಟು\n• ಅಕ್ಕಿ ಹೊಟ್ಟು + ಎಣ್ಣೆ ಕೇಕ್ 3-4:1 ಅನುಪಾತದಲ್ಲಿ ಮಿಶ್ರಣ ಮಾಡಿ\n• ಕಿರಿಯ ಮೀನು (1-2 ಸೆಂಮೀ): ದಿನಕ್ಕೆ 5-10% ತೂಕ, 4-5 ಬಾರಿ\n• ಮಧ್ಯಮ ಮೀನು (2-10 ಸೆಂಮೀ): ದಿನಕ್ಕೆ 3-5% ತೂಕ, 3 ಬಾರಿ\n• ದೊಡ್ಡ ಮೀನು (10 ಸೆಂಮೀ ಮೇಲೆ): ದಿನಕ್ಕೆ 2-3% ತೂಕ, 2-3 ಬಾರಿ\n• ಚಳಿಗಾಲ (ನವೆಂಬರ್-ಫೆಬ್ರವರಿ): ಆಹಾರ ಅರ್ಧ ಮಾಡಿ\n• ಮಳೆಗಾಲ: ನೀರು ಕಲುಷಿತವಾದರೆ ಆಹಾರ ಕಡಿಮೆ ಮಾಡಿ\n• ಸಮಯ: ಬೆಳಿಗೆ 8-9, ಮಧ್ಯಾಹ್ನ 1-2, ಸಂಜೆ 4-5",
        "water_quality": "ಕೊಳದ ನೀರಿನ ಗುಣಮಟ್ಟ:\n• ತಾಪಮಾನ: 25-32°C ಉತ್ತಮ (28-30°C ಅತ್ಯುತ್ತಮ)\n• pH: 6.5-8.5 (7.0-8.0 ಉತ್ತಮ)\n• ಆಕ್ಸಿಜನ್: 5 mg/L ಗಿಂತ ಹೆಚ್ಚು (3 mg/L ಕೆಳಗೆ ಅಪಾಯ)\n• ಅಮೋನಿಯಾ: 0 ppm (0.5 ppm ಮೇಲೆ ವಿಷ)\n• ಬೇಸಿಗೆ: ಆಕ್ಸಿಜನ್ ಹೆಚ್ಚು ಬೇಕು, ದಿನಕ್ಕೆ 8-12 ಗಂಟೆ ಏರೇಟರ್ ಹಾಕಿ\n• ಮಳೆಗಾಲ: ನೀರು ಹರಿದುಹೋಗಬಹುದು, ಆಹಾರ ಕಡಿಮೆ ಮಾಡಿ",
        "disease": "ಮೀನಿನ ಸಾಮಾನ್ಯ ರೋಗಗಳು:\n• ಬಿಳಿ ಕಲೆ (Ich): ಪ್ರೋಟೋಜೋವಾನ್ ಪರಾಸೈಟ್, ತಾಪಮಾನ 30°C ಮಾಡಿ 3-5 ದಿನ, ಉಪ್ಪು (2-3 ppt), ಮೆಥಿಲೀನ್ ಬ್ಲೂ\n• ಬಾಲ ಸಡನ/ಫಿನ್ ರೋಟ್: ದೇಹದಲ್ಲಿ/ಫಿನ್‌ನಲ್ಲಿ ರಕ್ತದ ಗೆರೆಗಳು, ಹುಣ್ಣುಗಳು. ನೀರು ಸ್ವಚ್ಛ ಮಾಡಿ, ಆಕ್ಸಿಟೆಟ್ರಾಸೈಕ್ಲೀನ್ 50mg/kg ಆಹಾರಕ್ಕೆ\n• ಉಬ್ಬಿದ ಹೊಟ್ಟೆ: ಹೊಟ್ಟೆ ಉಬ್ಬಿದೆ, ಹುಳ್ಳುಗಳು ನಿಂತಿವೆ. ಮೀನನ್ನು ಪ್ರತ್ಯೇಕಿಸಿ, ಉಪ್ಪು (5 ppt), ಆಕ್ಸಿಟೆಟ್ರಾಸೈಕ್ಲೀನ್ 20mg/kg ಆಹಾರಕ್ಕೆ\n• ಕೆಂಪು ರೋಗ (Aeromonas): ಕೆಂಪು ಹುಣ್ಣುಗಳು, ರಕ್ತಸ್ರಾವ. ಆಕ್ಸಿಟೆಟ್ರಾಸೈಕ್ಲೀನ್ 50mg/kg ಆಹಾರಕ್ಕೆ, ನೀರು ಸ್ವಚ್ಛ ಮಾಡಿ\n• ಶಿಲೀಂಧ್ರ (Saprolegniasis): ಹತ್ತಿಯಂತ ಬಿಳಿ ಬೆಳವಣಿಗೆ. ಮಲಾಖೈಟ್ ಗ್ರೀನ್ 0.1 ppm, ಪೊಟ್ಯಾಷಿಯಮ್ ಪರ್ಮಾಂಗನೇಟ್ 2 ppm\n\nತಡೆಗಟ್ಟುವುದು: ಹೊಸ ಮೀನನ್ನು ಪ್ರತ್ಯೇಕವಾಗಿಡಿ, ನೀರನ್ನು ಸ್ವಚ್ಛವಾಗಿಡಿ, ಹೆಚ್ಚು ಮೀನು ಇಡಬೇಡಿ, ಒತ್ತಡ ಕಡಿಮೆ ಮಾಡಿ.",
        "rohu": "ರೋಹು (Labeo rohita) - ಭಾರತೀಯ ಮುಖ್ಯ ಕಾರ್ಪ್:\n• ಬಗೆ: ತಳಭಾಗದಲ್ಲಿ ತಿನ್ನುವ, ಎಲ್ಲವನ್ನೂ ತಿನ್ನುವ\n• ಬೆಳವಣಿಗೆ: ಒಂದು ವರ್ಷದಲ್ಲಿ 700-800 ಗ್ರಾಂ, 35-45 ಸೆಂಮೀ ಉದ್ದ\n• ತಾಪಮಾನ: 25-32°C ಉತ್ತಮ (14°C ಕೆಳಗೆ ಬೆಳೆಯುವುದಿಲ್ಲ)\n• ಸಂಖ್ಯೆ: ಮಿಶ್ರ ಕೃಷಿಯಲ್ಲಿ 20-30% ಇರಿಸಿ\n• ಮಾರುಕಟ್ಟೆ: ಬೇಡಿಕೆ ಹೆಚ್ಚು, ಉತ್ತಮ ಬೆಲೆ",
        "catla": "ಕ್ಯಾಟ್ಲಾ (Catla catla) - ಭಾರತೀಯ ಮುಖ್ಯ ಕಾರ್ಪ್:\n• ಬಗೆ: ಮೇಲ್ಭಾಗದಲ್ಲಿ ತಿನ್ನುವ, ಸಸ್ಯಾಹಾರಿ\n• ಬೆಳವಣಿಗೆ: 12 ತಿಂಗಳಲ್ಲಿ 1-2 ಕೆಜಿ, ಗರಿಷ್ಠ 20 ಕೆಜಿ\n• ಆಹಾರ: ಜಲ ಸಸ್ಯಗಳು, ಪಾಚಿ, ಪೂರಕ ಆಹಾರ\n• ತಾಪಮಾನ: 25-32°C ಉತ್ತಮ\n• ಸಂಖ್ಯೆ: ಮಿಶ್ರ ಕೃಷಿಯಲ್ಲಿ 30-40% ಇರಿಸಿ\n• ಮಾರುಕಟ್ಟೆ: 1-2 ಕೆಜಿ ಬೇಡಿಕೆ, ತಾಜಾ ಮಾರಾಟ",
        "mrigal": "ಮ್ರಿಗಲ್ (Cirrhinus cirrhosus) - ಭಾರತೀಯ ಮುಖ್ಯ ಕಾರ್ಪ್:\n• ಬಗೆ: ತಳಭಾಗದಲ್ಲಿ ತಿನ್ನುವ, ಕಸದ ತಿನ್ನುವ\n• ಬೆಳವಣಿಗೆ: 12 ತಿಂಗಳಲ್ಲಿ 0.8-1.2 ಕೆಜಿ\n• ಆಹಾರ: ಸಾವಯವ ಗೊಬ್ಬರ, ಅಕ್ಕಿ ಹೊಟ್ಟು\n• ಸಂಖ್ಯೆ: ಮಿಶ್ರ ಕೃಷಿಯಲ್ಲಿ 15-20% ಇರಿಸಿ\n• ತಾಪಮಾನ: 25-32°C ಉತ್ತಮ",
        "stocking": "ಮೀನು ಇಡುವ ಮಾರ್ಗದರ್ಶನ:\n• ಸಾಮಾನ್ಯ: ಎಕರೆಗೆ 1,000-2,000 ಮೀನು\n• ಅರ್ಧ-ತೀವ್ರ: ಎಕರೆಗೆ 3,000-6,000 ಮೀನು (ಶಿಫಾರಸು)\n• ತೀವ್ರ: ಎಕರೆಗೆ 8,000-15,000 ಮೀನು (ಏರೇಟರ್ ಜೊತೆ)\n• ಕೊಳ ಆಳ: 1.5-2.5 ಮೀಟರ್\n• ಶಿಫಾರಸು: ರೋಹು 30%, ಕ್ಯಾಟ್ಲಾ 30%, ಮ್ರಿಗಲ್ 20%, ಇತರೆ 20%",
        "summer": "ಬೇಸಿಗೆ ನಿರ್ವಹಣೆ (ಮಾರ್ಚ್-ಜೂನ್):\n• ಆಕ್ಸಿಜನ್ ಹೆಚ್ಚು ಬೇಕು, DO ಕಡಿಮೆ\n• ದಿನಕ್ಕೆ 8-12 ಗಂಟೆ ಏರೇಟರ್ ಹಾಕಿ\n• ದಿನಕ್ಕೆ ತಾಪಮಾನ ಪರೀಕ್ಷಿಸಿ (28-30°C ಉತ್ತಮ)\n• ಬೆಳಿಗೆ ಮತ್ತು ಸಂಜೆ ಆಹಾರ ಕೊಡಿ\n• 35°C ಮೇಲೆ ಬಿಸಿ ಒತ್ತಡ",
        "monsoon": "ಮಳೆಗಾಲ ನಿರ್ವಹಣೆ (ಜುಲೈ-ಅಕ್ಟೋಬರ್):\n• ನೀರು ಹರಿದುಹೋಗುವ ಅಪಾಯ\n• ನೀರಿನ ಗುಣಮಟ್ಟ ಕೆಟ್ಟಾಗುವುದು\n• ನೀರು ಕಲುಷಿತವಾದರೆ ಆಹಾರ ಕಡಿಮೆ ಮಾಡಿ\n• ಕೊಳದ ಗಡಿಗಳನ್ನು ಬಲಪಡಿಸಿ\n• ರೋಗ ಹರಡುವಿಕೆ ಗಮನಿಸಿ",
        "winter": "ಚಳಿಗಾಲ ನಿರ್ವಹಣೆ (ನವೆಂಬರ್-ಫೆಬ್ರವರಿ):\n• ಮೀನಿನ ಚಯಾಪಚಯ ಕಡಿಮೆ\n• ಬೆಳವಣಿಗೆ ನಿಧಾನ\n• ಆಹಾರ 50% ಕಡಿಮೆ ಮಾಡಿ\n• ಶಿಲೀಂಧ್ರ ರೋಗದ ಅಪಾಯ\n• ನೀರಿನ ಆಳ ಕಾಪಾಡಿ (ಆಳ = ಬೆಚ್ಚ)\n• ದಿನಕ್ಕೆ 2-4 ಗಂಟೆ ಏರೇಟರ್",
        "harvest": "ಕೊಯ್ಲು ಮಾರ್ಗದರ್ಶನ:\n• ರೋಹು/ಕ್ಯಾಟ್ಲಾ: 12-15 ತಿಂಗಳು (1-1.5 ಕೆಜಿ)\n• ಮ್ರಿಗಲ್: 10-12 ತಿಂಗಳು (0.8-1.2 ಕೆಜಿ)\n• ಉತ್ತಮ ಸಮಯ: ಬೆಳಿಗೆ, ತಂಪು ಹವಾಮಾನ\n• ವಿಧಾನ: ಭಾಗಶಃ ಕೊಯ್ಲು (ಜಾಲ) ಅಥವಾ ಸಂಪೂರ್ಣ ಕೊಯ್ಲು (ನೀರು ಹಾಕಿ)\n• ಕೊಯ್ಲು 24 ಗಂಟೆ ಮೊದಲು ಆಹಾರ ನಿಲ್ಲಿಸಿ",
        "pond_prep": "ಕೊಳ ಸಿದ್ಧತೆ ಮಾರ್ಗದರ್ಶನ:\n• 2-3 ವಾರ ಕೊಳ ಒಣಗಿಸಿ ಕೀಟಗಳನ್ನು ಕೊಲ್ಲಿ\n• ಕೆಸರು ಮತ್ತು ಮಣ್ಣು ತೆಗೆದುಹಾಕಿ (5-10 ಸೆಂಮೀ ಆಳ)\n• ಸುಣ್ಣ: ಎಕರೆಗೆ 200-300 ಕೆಜಿ\n• ಮೀನು ಇಡುವ 15-20 ದಿನ ಮೊದಲು ನೀರು ತುಂಬಿ\n• ಸಾವಯವ ಗೊಬ್ಬರ: ಎಕರೆಗೆ 5000 ಕೆಜಿ ಹಸುವಿನ ಗೊಬ್ಬರ",
        "fish_selection": "ಮೀನು ಆಯ್ಕೆ ಮಾರ್ಗದರ್ಶನ:\n• ಹೊಸದಾರಿಗೆ: ರೋಹು, ಕ್ಯಾಟ್ಲಾ, ಮ್ರಿಗಲ್ (ಭಾರತೀಯ ಮುಖ್ಯ ಕಾರ್ಪ್)\n• ವೇಗ ಬೆಳವಣಿಗೆ: ಕ್ಯಾಟ್ಲಾ, ಪಾಂಗಾಸಿಯಸ್\n• ಬಲವಾದ ಜಾತಿ: ಕಾಮನ್ ಕಾರ್ಪ್, ಟಿಲಾಪಿಯಾ\n• ಮಾರುಕಟ್ಟೆ ಬೇಡಿಕೆ: ರೋಹು (ಹೆಚ್ಚು), ಕ್ಯಾಟ್ಲಾ (ಹೆಚ್ಚು), ಮ್ರಿಗಲ್ (ಮಧ್ಯಮ)\n• ಮಿಶ್ರ ಅನುಪಾತ: ರೋಹು 30%, ಕ್ಯಾಟ್ಲಾ 30%, ಮ್ರಿಗಲ್ 20%, ಇತರೆ 20%",
        "market_prices": "ಮಾರುಕಟ್ಟೆ ಬೆಲೆ ಮಾರ್ಗದರ್ಶನ:\n• ಬೆಲೆಗಳು ಋತು ಮತ್ತು ಸ್ಥಳದ ಪ್ರಕಾರ ಬದಲಾಗುತ್ತವೆ\n• ಉತ್ತಮ ಬೆಲೆ: ಹಬ್ಬಿ ಮತ್ತು ಚಳಿಗಾಲ\n• ಸ್ಥಳೀಯ ಮಾರುಕಟ್ಟೆ: ಮಧ್ಯಸ್ಥರಿಗಿಂತ ಉತ್ತಮ ಬೆಲೆ\n• ಗಾತ್ರ ಮುಖ್ಯ: 1-1.5 ಕೆಜಿ ಉತ್ತಮ ಬೆಲೆ\n• ತಾಜಾ ಮೀನು ಪ್ರೀಮಿಯಂ ಬೆಲೆ",
        "equipment": "ಅಗತ್ಯ ಸಾಧನಗಳು:\n• ಏರೇಟರ್: ಬೇಸಿಗೆಗೆ ಅಗತ್ಯ (₹15,000-25,000)\n• ಜಾಲಗಳು: ಕಾಸ್ಟ್ ನೆಟ್, ಸೀನ್ ನೆಟ್ (₹5,000-10,000)\n• ನೀರು ಪರೀಕ್ಷಾ ಕಿಟ್: pH, ಆಕ್ಸಿಜನ್ (₹2,000-5,000)\n• ಆಹಾರ ಸಂಗ್ರಹ: ಏರ್-ಟೈಟ್ ಕಂಟೇನರ್ (₹1,000-2,000)\n• ಥರ್ಮೋಮೀಟರ್: ಡಿಜಿಟಲ್ (₹500-1,000)\n• ತೂಕ ಮಾಪಕ: ಮೀನಿಗೆ (₹2,000-3,000)",
        "schemes": "ಸರ್ಕಾರ ಸಹಾಯ:\n• PMMSY: ಪ್ರಧಾನ ಮಂತ್ರಿ ಮತ್ಸ್ಯ ಸಂಪದಾ ಯೋಜನೆ - 40% ಸಬ್ಸಿಡಿ\n• ರಾಜ್ಯ ಮೀನುಗಾರಿಕೆ ಯೋಜನೆಗಳು: ರಾಜ್ಯದ ಪ್ರಕಾರ ಬದಲಾಗುತ್ತವೆ\n• ಬ್ಯಾಂಕ್ ಸಾಲ: ಕಿಸಾನ್ ಕ್ರೆಡಿಟ್ ಕಾರ್ಡ್ ಮೀನು ಕೃಷಿಗೆ\n• ವಿಮಾ: ಮೀನು ಬೆಳೆ ವಿಮಾ ಲಭ್ಯ\n• ತರಬೇತಿ: ಮೀನುಗಾರಿಕೆ ಇಲಾಖೆಯಲ್ಲಿ ಉಚಿತ ತರಬೇತಿ",
        "default": "ನಮಸ್ಕಾರ! ನಾನು ನಿಮ್ಮ ದಕ್ಷಿಣ ಏಷ್ಯಾ ಮೀನು ಕೃಷಿ ಸಹಾಯಕ. ನಾನು ಸಹಾಯ ಮಾಡಬಹುದು:\n• ಮೀನಿನ ಜಾತಿಗಳು (ರೋಹು, ಕ್ಯಾಟ್ಲಾ, ಮ್ರಿಗಲ್, ಇತರೆ)\n• ಮೀನಿನ ರೋಗಗಳು ಮತ್ತು ಚಿಕಿತ್ಸೆ\n• ಆಹಾರ ಯೋಜನೆಗಳು ಮತ್ತು ವೇಳಾಪಟ್ಟಿ\n• ನೀರಿನ ಗುಣಮಟ್ಟ ನಿರ್ವಹಣೆ\n• ಋತುಮಾನ ನಿರ್ವಹಣೆ\n• ಮೀನು ಇಡುವುದು ಮತ್ತು ಕೊಯ್ಲು\n• ಕೊಳ ಸಿದ್ಧತೆ\n• ಸಾಧನಗಳ ಅಗತ್ಯ\n• ಸರ್ಕಾರ ಯೋಜನೆಗಳು\n\nನಿಮ್ಮ ಕೊಳದ ಬಗ್ಗೆ ಏನಾದರೂ ಕೇಳಿ!"
    },
    "te": {
        "fish_dying": "చేపలు చనిపోవడానికి కారణాలు:\n1. చెడు నీరు - pH పరిశీలించండి (6.5-8.5), అమోనియా (0), ఆక్సిజన్ (5 mg/L కంటే ఎక్కువ)\n2. వ్యాధి - తెల్ల మచ్చలు, ఫిన్ రాట్ చూడండి\n3. ఎక్కువ ఆహారం\n\nవెంటనే: నీటి పరీక్ష, ఆహారం 30% తగ్గించండి.",
        "feeding": "ఆహార మార్గదర్శకి:\n• మొత్తం: రోజుకు చేపల బరువు యొక్క 2-3%\n• సార్లు: రోజుకు 2-3 సార్లు\n• సమయం: ఉదయం 8-9, సాయంత్రం 4-5\n• చల్లనప్పుడు ఆహారం సగం\n• ఎక్కువ ఇవ్వకండి",
        "water_quality": "నీటి నాణ్యత పరిశీలన:\n• pH: 6.5-8.5\n• ఆక్సిజన్: 5 mg/L కంటే ఎక్కువ\n• అమోనియా: 0 ppm\n• నీరు పారదర్శకంగా ఉండాలి",
        "disease": "సాధారణ చేప వ్యాధులు:\n• తెల్ల మచ్చలు (Ich): ఉష్ణోగ్రత 30°C 3 రోజులు లేదా మందు\n• ఫిన్ రాట్: శుద్ధ నీరు + యాంటీబయాటిక్స్\n• ఉబ్బిన పొట్ట: వేరు చేయండి, ఉప్పు వేయండి\n• బ్యాక్టీరియా: ఎరుపు గాయలు - యాంటీబయాటిక్స్",
        "default": "నమస్తే! నేను మీ చేప సాగు సహాయకుడిని. వ్యాధి, ఆహారం, నీరు గురించి అడగండి!"
    },
    "ta": {
        "fish_dying": "மீன்கள் இறப்பதற்கான காரணங்கள்:\n1. மோசமான நீர் - pH சரிபார்க்கவும் (6.5-8.5), அம்மோனியா (0), ஆக்ஸிஜன் (5 mg/L க்கு மேல்)\n2. நோய் - வெள்ளை புள்ளிகள், ஃபின் ராட் பார்க்கவும்\n3. அதிக உணவு\n\nஉடனடி: நீர் சோதனை, உணவு 30% குறைக்கவும்.",
        "feeding": "உணவு வழிகாட்டி:\n• அளவு: நாளைக்கு மீன் எடையில் 2-3%\n• முறை: நாளுக்கு 2-3 முறை\n• நேரம்: காலை 8-9, மாலை 4-5\n• குளிரில் உணவு பாதி\n• அதிகம் கொடுக்கவேண்டாம்",
        "water_quality": "நீர் தரச் சோதனை:\n• pH: 6.5-8.5\n• ஆக்ஸிஜன்: 5 mg/L க்கு மேல்\n• அம்மோனியா: 0 ppm\n• நீர் தெளிவாக இருக்க வேண்டும்",
        "disease": "பொதுவான மீன் நோய்கள்:\n• வெள்ளை புள்ளிகள் (Ich): வெப்பநிலை 30°C 3 நாட்கள் அல்லது மருந்து\n• ஃபின் ராட்: சுத்தமான நீர் + நுண்ணுயிர்க்கொல்லி\n• வீக்கமான வயிறு: தனித்தனியாக்கவும், உப்பு சேர்க்கவும்\n• பாக்டீரியா: சிவப்பு புண்கள் - நுண்ணுயிர்க்கொல்லி",
        "default": "வணக்கம்! நான் உங்கள் மீன் வளர்ப்பு உதவியாளர். நோய், உணவு, நீர் பற்றி கேட்கவும்!"
    },
    "ml": {
        "fish_dying": "മത്സ്യങ്ങൾ മരിക്കാൻ കാരണങ്ങൾ:\n1. മോശം വെള്ളം - pH പരിശോധിക്കുക (6.5-8.5), അമോണിയ (0), ഓക്സിജൻ (5 mg/L-ൽ കൂടുതൽ)\n2. രോഗം - വെള്ള പൊട്ടുകൾ, ഫിൻ റോട്ട് നോക്കുക\n3. അധിക ഭക്ഷണം\n\nപെട്ടെന്ന്: വെള്ള പരിശോധന, ഭക്ഷണം 30% കുറയ്ക്കുക.",
        "feeding": "ഭക്ഷണ മാർഗ്ഗനിർദ്ദേശം:\n• അളവ്: ദിവസം മത്സ്യ ഭാരത്തിന്റെ 2-3%\n• തവണ: ദിവസം 2-3 തവണ\n• സമയം: രാവിലെ 8-9, വൈകുന്നേരം 4-5\n• തണുപ്പിൽ ഭക്ഷണം പകുതി\n• അധികം കൊടുക്കരുത്",
        "water_quality": "വെള്ള നിലവാര പരിശോധന:\n• pH: 6.5-8.5\n• ഓക്സിജൻ: 5 mg/L-ൽ കൂടുതൽ\n• അമോണിയ: 0 ppm\n• വെള്ളം വ്യക്തമായി കാണണം",
        "disease": "സാധാരണ മത്സ്യ രോഗങ്ങൾ:\n• വെള്ള പൊട്ടുകൾ (Ich): താപനില 30°C 3 ദിവസം അല്ലെങ്കിൽ മരുന്ന്\n• ഫിൻ റോട്ട്: വൃത്തിയായ വെള്ളം + ആന്റിബയോട്ടിക്\n• വീർത്ത വയർ: വേർതിരിക്കുക, ഉപ്പ് ചേർക്കുക\n• ബാക്ടീരിയ: ചുവന്ന മുറിവുകൾ - ആന്റിബയോട്ടിക്",
        "default": "നമസ്കാരം! ഞാൻ നിങ്ങളുടെ മത്സ്യ കൃഷി സഹായകനാണ്. രോഗം, ഭക്ഷണം, വെള്ളത്തെക്കുറിച്ച് ചോദിക്കൂ!"
    },
    "hi": {
        "fish_dying": "मछली मरने के कारण:\n1. खराब पानी - pH जांचें (6.5-8.5), अमोनिया (0), ऑक्सीजन (5 mg/L से ज्यादा)\n2. बीमारी फैल रही है - सफेद धब्बे, फिन रोट, सूजा हुआ पेट देखें\n3. ज्यादा खाना - पानी खराब होता है\n4. गर्मी या सर्दी का तनाव\n5. ऑक्सीजन कम - सुबह ज्यादा मरती है\n\nतुरंत करें: पानी जांचें, खाना 30% कम करें, बीमार मछली अलग करें, एरेटर लगाएं, मरी मछली तुरंत निकालें.",
        "feeding": "मछली को खिलाने के तरीके:\n• खाना: चावल का भूसा, गेहूं का भूसा, सरसों की खली, मूंगफली की खली, सोयाबीन, मछली का आहार\n• चावल भूसा + खली 3-4:1 का अनुपात\n• छोटी मछली (1-2 सेमी): रोज 5-10% वजन, 4-5 बार\n• मध्यम मछली (2-10 सेमी): रोज 3-5% वजन, 3 बार\n• बड़ी मछली (10 सेमी से ज्यादा): रोज 2-3% वजन, 2-3 बार\n• सर्दी (नवंबर-फरवरी): खाना आधा करें\n• बारिश: पानी गंदा हो तो खाना कम करें\n• समय: सुबह 8-9, दोपहर 1-2, शाम 4-5",
        "water_quality": "तालाब का पानी जांचें:\n• तापमान: 25-32°C अच्छा (28-30°C सबसे अच्छा)\n• pH: 6.5-8.5 (7.0-8.0 अच्छा)\n• ऑक्सीजन: 5 mg/L से ज्यादा (3 mg/L से कम खतरनाक)\n• अमोनिया: 0 ppm (0.5 ppm से ज्यादा जहरीला)\n• गर्मी: ऑक्सीजन ज्यादा चाहिए, रोज 8-12 घंटे एरेटर चलाएं\n• बारिश: पानी बह सकता है, खाना कम करें",
        "disease": "मछली की आम बीमारियां:\n• सफेद धब्बे (Ich): प्रोटोजोआ परजीवी, तापमान 30°C 3-5 दिन, नमक (2-3 ppt), मेथिलीन ब्लू\n• पूंछ सड़न/फिन रोट: शरीर/पंख पर खून की रेखाएं, घाव। पानी साफ करें, ऑक्सीटेट्रासाइक्लीन 50mg/kg खाने में\n• सूजा हुआ पेट: पेट सूजा, स्केल उठे हुए। मछली अलग करें, नमक (5 ppt), ऑक्सीटेट्रासाइक्लीन 20mg/kg खाने में\n• लाल रोग (Aeromonas): लाल घाव, खून बहना। ऑक्सीटेट्रासाइक्लीन 50mg/kg खाने में, पानी साफ करें\n• फंगस (Saprolegniasis): सूती जैसा सफेद विकास। मैलाकाइट ग्रीन 0.1 ppm, पोटाशियम परमैंगनेट 2 ppm\n• अर्गुलस (मछली का जूं): दिखाई देने वाले परजीवी, मछली रगड़ती है। पोटाशियम परमैंगनेट स्नान, हाथ से निकालें",
        "rohu": "रोहू (Labeo rohita) - भारतीय मुख्य कार्प:\n• प्रकार: तल पर खाने वाली, सब कुछ खाने वाली\n• विकास: एक साल में 700-800 ग्राम, 35-45 सेमी लंबाई\n• तापमान: 25-32°C अच्छा (14°C से नीचे नहीं बढ़ती)\n• संख्या: मिश्रित कृषि में 20-30% डालें\n• बाजार: मांग ज्यादा, अच्छी कीमत",
        "catla": "कटला (Catla catla) - भारतीय मुख्य कार्प:\n• प्रकार: सतह पर खाने वाली, शाकाहारी\n• विकास: 12 महीने में 1-2 किलो, अधिकतम 20 किलो\n• खाना: जलीय पौधे, शैवाल, पूरक आहार\n• तापमान: 25-32°C अच्छा\n• संख्या: मिश्रित कृषि में 30-40% डालें\n• बाजार: 1-2 किलो की मांग, ताजा बिक्री",
        "mrigal": "मृगल (Cirrhinus cirrhosus) - भारतीय मुख्य कार्प:\n• प्रकार: तल पर खाने वाली, कचरा खाने वाली\n• विकास: 12 महीने में 0.8-1.2 किलो\n• खाना: जैविक खाद, चावल का भूसा\n• संख्या: मिश्रित कृषि में 15-20% डालें\n• तापमान: 25-32°C अच्छा",
        "stocking": "मछली डालने के निर्देश:\n• सामान्य: एक एकड़ में 1,000-2,000 मछली\n• अर्ध-तीव्र: एक एकड़ में 3,000-6,000 मछली (सिफारिश)\n• तीव्र: एक एकड़ में 8,000-15,000 मछली (एरेटर के साथ)\n• तालाब गहराई: 1.5-2.5 मीटर\n• सिफारिश: रोहू 30%, कटला 30%, मृगल 20%, अन्य 20%",
        "summer": "गर्मी प्रबंधन (मार्च-जून):\n• ऑक्सीजन ज्यादा चाहिए, DO कम\n• रोज 8-12 घंटे एरेटर चलाएं\n• रोज तापमान जांचें (28-30°C अच्छा)\n• सुबह और शाम खाना दें\n• 35°C से ऊपर गर्मी का तनाव",
        "monsoon": "बारिश प्रबंधन (जुलाई-अक्टूबर):\n• पानी बहने का खतरा\n• पानी की गुणवत्ता खराब होना\n• पानी गंदा हो तो खाना कम करें\n• तालाब की मिट्टी मजबूत करें\n• बीमारी फैलने पर ध्यान दें",
        "winter": "सर्दी प्रबंधन (नवंबर-फरवरी):\n• मछली का चयापचय कम\n• विकास धीमा\n• खाना 50% कम करें\n• फंगल बीमारी का खतरा\n• पानी की गहराई बनाए रखें (गहरा = गर्म)\n• रोज 2-4 घंटे एरेटर",
        "harvest": "कटाई निर्देश:\n• रोहू/कटला: 12-15 महीने (1-1.5 किलो)\n• मृगल: 10-12 महीने (0.8-1.2 किलो)\n• अच्छा समय: सुबह, ठंडा मौसम\n• तरीका: आंशिक कटाई (जाल) या पूर्ण कटाई (पानी निकालना)\n• कटाई 24 घंटे पहले खाना बंद करें",
        "pond_prep": "तालाब तैयारी निर्देश:\n• 2-3 हफ्ते तालाब सूखाएं कीट मारने के लिए\n• कीचड़ और मिट्टी निकालें (5-10 सेमी गहरा)\n• चूना: एक एकड़ में 200-300 किलो\n• मछली डालने 15-20 दिन पहले पानी भरें\n• जैविक खाद: एक एकड़ में 5000 किलो गाय का गोबर",
        "fish_selection": "मछली चयन निर्देश:\n• नए के लिए: रोहू, कटला, मृगल (भारतीय मुख्य कार्प)\n• तेज विकास: कटला, पांगासियस\n• मजबूत प्रजाति: कॉमन कार्प, तिलापिया\n• बाजार मांग: रोहू (ज्यादा), कटला (ज्यादा), मृगल (मध्यम)\n• मिश्रित अनुपात: रोहू 30%, कटला 30%, मृगल 20%, अन्य 20%",
        "market_prices": "बाजार कीमत निर्देश:\n• कीमतें मौसम और जगह के हिसाब से बदलती हैं\n• अच्छी कीमत: त्योहार और सर्दी\n• स्थानीय बाजार: बिचौलियों से बेहतर कीमत\n• आकार महत्वपूर्ण: 1-1.5 किलो अच्छी कीमत\n• ताजा मछली प्रीमियम कीमत",
        "equipment": "जरूरी उपकरण:\n• एरेटर: गर्मी के लिए जरूरी (₹15,000-25,000)\n• जाल: कास्ट नेट, सीन नेट (₹5,000-10,000)\n• पानी जांच किट: pH, ऑक्सीजन (₹2,000-5,000)\n• खाना भंडार: एयर-टाइट कंटेनर (₹1,000-2,000)\n• थर्मामीटर: डिजिटल (₹500-1,000)\n• तौल मशीन: मछली के लिए (₹2,000-3,000)",
        "schemes": "सरकारी सहायता:\n• PMMSY: प्रधानमंत्री मत्स्य संपदा योजना - 40% सब्सिडी\n• राज्य मत्स्य योजनाएं: राज्य के हिसाब से बदलती हैं\n• बैंक ऋण: किसान क्रेडिट कार्ड मछली पालन के लिए\n• बीमा: मछली फसल बीमा उपलब्ध\n• प्रशिक्षण: मत्स्य विभाग में मुफ्त प्रशिक्षण",
        "default": "नमस्ते! मैं आपका दक्षिण एशियाई मछली पालन सहायक हूं। मैं मदद कर सकता हूं:\n• मछली की प्रजातियां (रोहू, कटला, मृगल, अन्य)\n• मछली की बीमारियां और इलाज\n• खाने की योजनाएं और समय सारणी\n• पानी की गुणवत्ता प्रबंधन\n• मौसमी प्रबंधन\n• मछली डालना और कटाई\n• तालाब तैयारी\n• उपकरणों की जरूरत\n• सरकारी योजनाएं\n\nअपने तालाब के बारे में कुछ भी पूछें!"
    }
}

KEYWORDS = {
    "en": {
        "fish_dying": ["dying", "dead", "mortality", "death", "killed", "lost fish"],
        "feeding": ["feed", "food", "eating", "diet", "nutrition", "hungry"],
        "water_quality": ["water", "ph", "oxygen", "temperature", "quality", "clear", "dirty"],
        "disease": ["disease", "sick", "illness", "infection", "spots", "rot", "parasite"],
        "rohu": ["rohu", "labeo", "carp", "major carp"],
        "catla": ["catla", "surface feeder", "plankton"],
        "mrigal": ["mrigal", "cirrhinus", "bottom feeder"],
        "stocking": ["stock", "stocking", "density", "put", "add", "introduce", "how many"],
        "pond_prep": ["pond", "prepare", "preparation", "dry", "lime", "manure", "fertilize", "new pond"],
        "fish_selection": ["which fish", "select fish", "best fish", "choose fish", "fish type", "species"],
        "market_prices": ["price", "cost", "sell", "market", "rate", "money", "profit"],
        "equipment": ["equipment", "tools", "aerator", "net", "kit", "machine", "pump"],
        "schemes": ["scheme", "subsidy", "government", "loan", "support", "help", "funding"],
        "summer": ["summer", "hot", "heat", "march", "april", "may", "june", "warm"],
        "monsoon": ["monsoon", "rain", "rainy", "july", "august", "september", "october", "flood"],
        "winter": ["winter", "cold", "november", "december", "january", "february", "chill"],
        "harvest": ["harvest", "catch", "catching", "sell", "market", "sell fish", "harvesting"]
    },
    "kn": {
        "fish_dying": ["ಸಾಯುತ್ತಿದೆ", "ಸತ್ತ", "ಮರಣ", "ಕಳೆದುಕೊಂಡ", "ಮೀನು ಸಾವು"],
        "feeding": ["ತಿನಿಸು", "ಆಹಾರ", "ತಿನ್ನುವ", "ಆಹಾರ", "ಪೋಷಣೆ"],
        "water_quality": ["ನೀರು", "pH", "ಆಕ್ಸಿಜನ್", "ತಾಪಮಾನ", "ಗುಣಮಟ್ಟ", "ಸ್ಪಷ್ಟ", "ಕೊಳಕು"],
        "disease": ["ರೋಗ", "ಅನಾರೋಗ್ಯ", "ಸೋಂಕು", "ಕಣಗಳು", "ರೋಟ್", "ಪರಾಸೈಟ್"],
        "pond_prep": ["ಕೊಳ", "ಸಿದ್ಧತೆ", "ಒಣಗಿಸು", "ಸುಣ್ಣ", "ಸಂಸ್ಕರಣ"],
        "fish_selection": ["ಯಾವ ಮೀನು", "ಆಯ್ಕೆ", "ಮೀನಿನ ಪ್ರಕಾರ"],
        "market_prices": ["ಬೆಲೆ", "ಮಾರುಕಟ್ಟೆ", "ದರ", "ಹಣ"],
        "equipment": ["ಸಾಧನ", "ಉಪಕರಣ", "ಯಂತ್ರ"],
        "schemes": ["ಯೋಜನೆ", "ಸಹಾಯ", "ಸರ್ಕಾರ", "ಸಬ್ಸಿಡಿ"]
    },
    "hi": {
        "fish_dying": ["मर", "मृत", "मृत्यु", "खो", "मछली मर"],
        "feeding": ["खिला", "भोजन", "खाना", "आहार", "पोषण"],
        "water_quality": ["पानी", "pH", "ऑक्सीजन", "तापमान", "गुणवत्ता", "साफ", "गंदा"],
        "disease": ["रोग", "बीमारी", "संक्रमण", "दाग", "सड़न"],
        "pond_prep": ["तालाब", "तैयारी", "सूखा", "चूना", "खाद"],
        "fish_selection": ["कौन सी मछली", "चुनाव", "मछली का प्रकार"],
        "market_prices": ["कीमत", "बाजार", "दर", "पैसा"],
        "equipment": ["उपकरण", "मशीन", "पंप"],
        "schemes": ["योजना", "सहायता", "सरकार", "सब्सिडी"]
    },
    "te": {
        "fish_dying": ["చనిపోతున్న", "చనిపోయిన", "మరణం", "సావు"],
        "feeding": ["ఆహారం", "తినిపించ", "ఎంత"],
        "water_quality": ["నీరు", "pH", "ఆక్సిజన్", "ఉష్ణోగ్రత", "నాణ్యత"],
        "disease": ["వ్యాధి", "అనారోగ్యం", "సోకు", "తెల్ల", "ఉబ్బిన"],
        "pond_prep": ["చేప", "సిద్ధత", "ఎండింగా", "సున్నం"],
        "fish_selection": ["ఏ చేప", "ఎంపిక", "చేప రకం"],
        "market_prices": ["ధర", "మార్కెట్", "డబ్బు"],
        "equipment": ["పరికరాలు", "యంత్రం"],
        "schemes": ["పథకం", "సహాయ", "ప్రభుత్వం"]
    },
    "ta": {
        "fish_dying": ["இறக்கின்ற", "இறந்த", "மரணம்", "சாவு"],
        "feeding": ["உணவு", "தின்", "எவ்வளவு"],
        "water_quality": ["நீர்", "pH", "ஆக்ஸிஜன்", "வெப்பநிலை", "தரம்"],
        "disease": ["நோய்", "அனாரோக்கியம்", "தொற்று", "வெள்ளை", "வீக்கம்"],
        "pond_prep": ["குளம்", "தயாரிப்பு", "உலர்வு", "சுண்ணாம்பு"],
        "fish_selection": ["எந்த மீன்", "தேர்வு", "மீன் வகை"],
        "market_prices": ["விலை", "சந்தை", "பணம்"],
        "equipment": ["உபகரணம்", "இயந்திரம்"],
        "schemes": ["திட்டம்", "உதவி", "அரசு"]
    },
    "ml": {
        "fish_dying": ["മരിക്കുന്നു", "മരിച്ച", "മരണം", "സാവ്"],
        "feeding": ["ഭക്ഷണം", "തീറ്റ", "എത്ര"],
        "water_quality": ["വെള്ളം", "pH", "ഓക്സിജൻ", "താപനില", "നിലവാരം"],
        "disease": ["രോഗം", "അനാരോഗ്യം", "സോക്ക്", "വെള്ള", "വീർത്ത"],
        "pond_prep": ["കുളം", "തയ്യാറാക്കൽ", "ഉണങ്ങൽ", "ചുണ്ണാമ്പ്"],
        "fish_selection": ["ഏത് മത്സ്യം", "തിരഞ്ഞെടുക്കൽ", "മത്സ്യ ഇനം"],
        "market_prices": ["വില", "വിപണി", "പണം"],
        "equipment": ["ഉപകരണം", "യന്ത്രം"],
        "schemes": ["പദ്ധതി", "സഹായം", "സർക്കാർ"]
    }
}

async def get_gemini_response(message: str, language: str, conversation_history: List[dict] = None) -> str:
    """Get response from Google Gemini API"""
    if not GEMINI_API_KEY:
        print("GEMINI_API_KEY is missing")
        return None
    
    if not gemini_model:
        print("gemini_model is None")
        return None
    
    try:
        print(f"Calling Gemini API with message: {message}")
        # Build context from conversation history
        context = ""
        if conversation_history:
            context = "Previous conversation:\n"
            for msg in conversation_history[-3:]:  # Last 3 messages for context
                if msg.get("role") == "user":
                    context += f"Farmer: {msg.get('content', '')}\n"
                elif msg.get("role") == "assistant":
                    context += f"Advisor: {msg.get('content', '')}\n"
        
        # Construct prompt with South Asian aquaculture knowledge base
        prompt = f"{SOUTH_ASIAN_AQUACULTURE_KNOWLEDGE}\n\n{context}\n\nCurrent question: {message}"
        
        # Generate response
        response = gemini_model.generate_content(
            prompt,
            generation_config=genai.types.GenerationConfig(
                temperature=0.7,
                max_output_tokens=300,
                top_p=0.8,
                top_k=40
            )
        )
        
        if response and response.text:
            print(f"Gemini response received: {response.text[:100]}...")
            return response.text.strip()
        else:
            print("Gemini response was empty")
            
    except Exception as e:
        print(f"Gemini API error: {e}")
    
    return None

async def get_openai_response(message: str, language: str) -> str:
    """Get response from OpenAI API (fallback)"""
    if not OPENAI_API_KEY:
        return None
    
    try:
        async with httpx.AsyncClient() as client:
            system_prompt = """You are a helpful fish farming assistant. Provide practical, actionable advice for small-scale fish farmers in India. 
Keep responses concise (2-3 paragraphs max), use simple language, and always mention that farmers should consult local experts for final decisions."""
            
            response = await client.post(
                "https://api.openai.com/v1/chat/completions",
                headers={"Authorization": f"Bearer {OPENAI_API_KEY}"},
                json={
                    "model": "gpt-3.5-turbo",
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": message}
                    ],
                    "max_tokens": int(os.getenv("AI_MAX_TOKENS", 300)),
                    "temperature": float(os.getenv("AI_TEMPERATURE", 0.7))
                },
                timeout=15.0
            )
            if response.status_code == 200:
                return response.json()["choices"][0]["message"]["content"]
    except Exception as e:
        print(f"OpenAI API error: {e}")
    
    return None

async def get_ai_response(message: str, language: str, conversation_history: List[dict] = None) -> str:
    """Try to get response from AI API based on configured provider"""
    if not USE_AI_API:
        return None
    
    # Try Gemini first (preferred)
    if AI_MODEL_PROVIDER == "gemini" and gemini_model:
        response = await get_gemini_response(message, language, conversation_history)
        if response:
            return response
    
    # Fallback to OpenAI if available
    if OPENAI_API_KEY:
        return await get_openai_response(message, language)
    
    return None

def extract_parameters(message: str) -> dict:
    """Extract numeric parameters from message"""
    import re
    params = {}
    
    # Extract pH values (typically 0-14)
    ph_matches = re.findall(r'ph\s*[:=]?\s*(\d+\.?\d*)', message.lower())
    if ph_matches:
        params['ph'] = float(ph_matches[0])
    
    # Extract temperature values
    temp_matches = re.findall(r'(\d+\.?\d*)\s*[°c]*', message.lower())
    if temp_matches:
        params['temperature'] = float(temp_matches[0])
    
    # Extract fish counts
    count_matches = re.findall(r'(\d+)\s*(?:fish|मछली|ಮೀನು|చేప|மீன்|മത്സ്യം)', message.lower())
    if count_matches:
        params['fish_count'] = int(count_matches[0])
    
    return params

def detect_intent(message: str, language: str) -> str:
    """Detect user intent based on keywords with scoring"""
    message_lower = message.lower()
    keywords = KEYWORDS.get(language, KEYWORDS["en"])
    
    scores = {}
    for intent, words in keywords.items():
        score = sum(1 for word in words if word in message_lower)
        if score > 0:
            scores[intent] = score
    
    if scores:
        return max(scores, key=scores.get)
    return "default"

def detect_multiple_intents(message: str, language: str) -> list:
    """Detect multiple intents in a single message"""
    message_lower = message.lower()
    keywords = KEYWORDS.get(language, KEYWORDS["en"])
    
    detected_intents = []
    for intent, words in keywords.items():
        if any(word in message_lower for word in words):
            detected_intents.append(intent)
    
    return detected_intents if detected_intents else ["default"]

def get_local_response(intent: str, language: str, params: dict = None) -> str:
    """Get local response with conditional logic based on parameters"""
    kb = KNOWLEDGE_BASE.get(language, KNOWLEDGE_BASE["en"])
    base_response = kb.get(intent, kb["default"])
    
    # Add conditional advice based on extracted parameters
    if params:
        if 'ph' in params:
            ph = params['ph']
            if ph < 6.5:
                base_response += f"\n\n⚠️ Your pH ({ph}) is too low! Add lime (chuna) at 50-100 kg per acre immediately."
            elif ph > 8.5:
                base_response += f"\n\n⚠️ Your pH ({ph}) is too high! Change some water and add cow dung or leaves."
        
        if 'temperature' in params:
            temp = params['temperature']
            if temp < 20:
                base_response += f"\n\n⚠️ Water is too cold ({temp}°C)! Reduce feeding by 50%."
            elif temp > 32:
                base_response += f"\n\n⚠️ Water is too hot ({temp}°C)! Turn on aerators immediately."
    
    return base_response

def get_suggestions(intent: str, params: dict = None) -> list:
    """Get contextual suggestions based on intent and parameters"""
    suggestions_map = {
        "fish_dying": ["Check water quality", "Look for disease symptoms", "Reduce feeding", "Add aeration"],
        "feeding": ["How much to feed?", "Best feeding times", "Feed types for my fish", "Winter feeding guide"],
        "water_quality": ["How to test water?", "Ideal pH levels", "Oxygen management", "Summer water care"],
        "disease": ["White spot treatment", "Disease prevention", "Medicine dosage", "Quarantine guidelines"],
        "rohu": ["Feeding schedule", "Growth rate", "Stocking density", "Harvest timing"],
        "catla": ["Feeding schedule", "Growth rate", "Stocking density", "Harvest timing"],
        "mrigal": ["Feeding schedule", "Growth rate", "Stocking density", "Harvest timing"],
        "stocking": ["How many fish per acre?", "Species ratio", "Pond preparation", "Best time to stock"],
        "pond_prep": ["Pond drying time", "Liming process", "Fertilization schedule", "Water filling"],
        "fish_selection": ["Best fish for my pond", "Species compatibility", "Growth rates", "Market demand"],
        "market_prices": ["Current market rates", "Best selling time", "Local markets", "Price trends"],
        "equipment": ["Aerators needed", "Nets and tools", "Feed storage", "Water testing kits"],
        "schemes": ["Government subsidies", "Bank loans", "Insurance options", "Training programs"],
        "summer": ["Feeding adjustments", "Water quality care", "Disease prevention", "Aeration needs"],
        "monsoon": ["Feeding adjustments", "Water quality care", "Disease prevention", "Flood protection"],
        "winter": ["Feeding adjustments", "Water quality care", "Disease prevention", "Aeration needs"],
        "harvest": ["When to harvest?", "Harvest methods", "Market size", "Pre-harvest care"],
        "default": ["Ask about fish diseases", "Feeding questions", "Water quality check", "Species information"]
    }
    
    suggestions = suggestions_map.get(intent, suggestions_map["default"])
    
    # Add parameter-specific suggestions
    if params:
        if 'ph' in params:
            if params['ph'] < 6.5:
                suggestions.insert(0, "How to add lime to pond")
            elif params['ph'] > 8.5:
                suggestions.insert(0, "How to lower pH naturally")
    
    return suggestions[:4]

@router.post("/message", response_model=ChatResponse)
async def chat(request: ChatRequest):
    try:
        print(f"Chat request received: {request.message}")
        
        # Extract parameters from message
        params = extract_parameters(request.message)
        
        # Detect multiple intents
        intents = detect_multiple_intents(request.message, request.language)
        
        # Use primary intent for response
        primary_intent = intents[0]
        response = get_local_response(primary_intent, request.language, params)
        
        # Add follow-up context if multiple intents detected
        if len(intents) > 1:
            response += f"\n\nI also noticed you're asking about: {', '.join(intents[1:])}. Would you like more details on any of these?"
        
        # Add context from conversation history
        if request.conversation_history and len(request.conversation_history) > 0:
            last_user_msg = request.conversation_history[-1].get("content", "") if request.conversation_history[-1].get("role") == "user" else ""
            if last_user_msg and "water" in last_user_msg.lower() and "feed" in request.message.lower():
                response += "\n\nSince you were asking about water quality before, make sure to test pH before adjusting feeding rates."
        
        suggestions = get_suggestions(primary_intent, params)
        
        return ChatResponse(
            response=response,
            language=request.language,
            suggestions=suggestions,
            source="local"
        )
        
    except Exception as e:
        print(f"Chat error: {e}")
        raise HTTPException(status_code=500, detail="Error processing chat message")

def generate_contextual_suggestions(response: str) -> list:
    """Generate contextual suggestions based on AI response"""
    response_lower = response.lower()
    suggestions = []
    
    # Analyze response to generate relevant suggestions
    if "disease" in response_lower or "sick" in response_lower:
        suggestions.extend([
            "Upload fish photo for diagnosis",
            "Check water quality",
            "Isolate sick fish"
        ])
    elif "feed" in response_lower or "food" in response_lower:
        suggestions.extend([
            "Calculate feeding amount",
            "Best feeding times",
            "Food for cold weather"
        ])
    elif "water" in response_lower or "ph" in response_lower or "oxygen" in response_lower:
        suggestions.extend([
            "Test water parameters",
            "Check oxygen levels",
            "How to improve water quality"
        ])
    else:
        suggestions.extend([
            "Ask about fish diseases",
            "Feeding questions",
            "Water quality check"
        ])
    
    return suggestions[:4]  # Return top 4 suggestions

@router.get("/languages")
async def get_languages():
    return {
        "languages": [
            {"code": "en", "name": "English"},
            {"code": "kn", "name": "Kannada (ಕನ್ನಡ)"},
            {"code": "hi", "name": "Hindi (हिंदी)"},
            {"code": "te", "name": "Telugu (తెలుగు)"},
            {"code": "ta", "name": "Tamil (தமிழ்)"},
            {"code": "ml", "name": "Malayalam (മലയാളം)"}
        ]
    }
