from fastapi import APIRouter, HTTPException, UploadFile, File, Form
from pydantic import BaseModel
from typing import List, Optional
from ..ml_model import analyze_image, get_available_diseases, get_model_status
import io

router = APIRouter()

class SymptomRequest(BaseModel):
    symptoms: List[str]
    fish_type: str
    water_temperature: Optional[float] = None
    language: str = "en"

class DiseaseInfo(BaseModel):
    name: str
    probability: str
    symptoms: List[str]
    treatment: str
    prevention: str
    urgency: str

class DiseaseResponse(BaseModel):
    diagnosis: List[DiseaseInfo]
    general_advice: str

DISEASE_DATABASE = {
    "ich": {
        "en": {
            "name": "White Spot Disease (Ich)",
            "symptoms": ["white spots", "scratching", "rubbing against objects", "rapid breathing"],
            "symptom_weights": {"white spots": 3, "scratching": 2, "rubbing against objects": 2, "rapid breathing": 1},
            "treatment": "Warm the water to 30°C for 3 days. Add special medicine from fish shop (formalin 0.15ml per liter water).",
            "prevention": "Keep new fish separate for few days before adding to pond. Keep water clean. Avoid sudden weather changes.",
            "urgency": "High",
            "temperature_range": "15-30°C",
            "temperature_risk": "Higher risk below 25°C",
            "susceptible_fish": ["Catfish", "Tilapia", "Common Carp", "Rohu", "Mrigal"],
            "resistant_fish": ["Trout"]
        },
        "kn": {
            "name": "ಬಿಳಿ ಕಲೆ ರೋಗ",
            "symptoms": ["ಬಿಳಿ ಕಲೆ", "ಗೀಚುವುದು", "ವಸ್ತುಗಳಿಗೆ ಉರಚಿಕೊಳ್ಳುವುದು", "ವೇಗವಾದ ಉಸಿರಾಟ"],
            "symptom_weights": {"ಬಿಳಿ ಕಲೆ": 3, "ಗೀಚುವುದು": 2, "ವಸ್ತುಗಳಿಗೆ ಉರಚಿಕೊಳ್ಳುವುದು": 2, "ವೇಗವಾದ ಉಸಿರಾಟ": 1},
            "treatment": "3 ದಿನಗಳ ಕಾಲ ನೀರನ್ನು 30°C ಬಿಸಿಗೆ ಮಾಡಿ. ಮೀನಿನ ಅಂಗಡಿಯಿಂದ ವಿಶೇಷ ಔಷಧಿ (ಫಾರ್ಮಲಿನ್) ಸೇರಿಸಿ - ಲೀಟರ್ ನೀರಿಗೆ 0.15ml.",
            "prevention": "ಹೊಸ ಮೀನುಗಳನ್ನು ಕೆಲವು ದಿನ ಪ್ರತ್ಯೇಕವಾಗಿಡಿ. ನೀರನ್ನು ಸ್ವಚ್ಛವಾಗಿಡಿ. ಅಕಸ್ಮಾತ್ ತಾಪಮಾನ ಬದಲಾವಣೆಗಳನ್ನು ತಪ್ಪಿಸಿ.",
            "urgency": "ಹೆಚ್ಚು",
            "temperature_range": "15-30°C",
            "temperature_risk": "25°C ಕೆಳಗೆ ಹೆಚ್ಚಿನ ಅಪಾಯ",
            "susceptible_fish": ["Catfish", "Tilapia", "Common Carp", "Rohu", "Mrigal"],
            "resistant_fish": ["Trout"]
        },
        "hi": {
            "name": "सफेद धब्बा रोग",
            "symptoms": ["सफेद धब्बे", "खुजली", "वस्तुओं पर रगड़ना", "तेज सांस"],
            "symptom_weights": {"सफेद धब्बे": 3, "खुजली": 2, "वस्तुओं पर रगड़ना": 2, "तेज सांस": 1},
            "treatment": "3 दिनों के लिए पानी का तापमान 30°C बढ़ाएं। मछली की दुकान से खास दवाई (फॉर्मलिन) डालें - प्रति लीटर पानी 0.15ml।",
            "prevention": "नई मछली को तालाब में डालने से पहले कुछ दिन अलग रखें। पानी साफ रखें। अचानक मौसम बदलाव से बचें।",
            "urgency": "उच्च",
            "temperature_range": "15-30°C",
            "temperature_risk": "25°C से नीचे अधिक जोखिम",
            "susceptible_fish": ["Catfish", "Tilapia", "Common Carp", "Rohu", "Mrigal"],
            "resistant_fish": ["Trout"]
        }
    },
    "fin_rot": {
        "en": {
            "name": "Fin Damage (Rot)",
            "symptoms": ["fin damage", "fin edges white", "torn fins", "redness at fin base"],
            "symptom_weights": {"fin damage": 2, "fin edges white": 2, "torn fins": 2, "redness at fin base": 3},
            "treatment": "Clean the water immediately. Use infection medicine (antibiotics) from vet shop - 10mg per liter.",
            "prevention": "Keep water clean. Don't put too many fish together. Treat injured fish quickly.",
            "urgency": "Medium",
            "temperature_range": "20-35°C",
            "temperature_risk": "Higher risk in warm, dirty water",
            "susceptible_fish": ["Catfish", "Tilapia", "Common Carp", "Pangasius"],
            "resistant_fish": []
        },
        "kn": {
            "name": "ಫಿನ್ ಹಾನಿ (ಸಡನ್)",
            "symptoms": ["ಫಿನ್ ಹಾನಿ", "ಫಿನ್ ಅಂಚುಗಳು ಬಿಳಿ", "ಇರಕ್ಕಲಾದ ಫಿನ್", "ಫಿನ್ ಮೂಲದಲ್ಲಿ ಕೆಂಪು"],
            "symptom_weights": {"ಫಿನ್ ಹಾನಿ": 2, "ಫಿನ್ ಅಂಚುಗಳು ಬಿಳಿ": 2, "ಇರಕ್ಕಲಾದ ಫಿನ್": 2, "ಫಿನ್ ಮೂಲದಲ್ಲಿ ಕೆಂಪು": 3},
            "treatment": "ತಕ್ಷಣ ನೀರನ್ನು ಶುದ್ಧ ಮಾಡಿ. ಪಶು ವೈದ್ಯ ಅಂಗಡಿಯಿಂದ ಸೋಂಕು ಔಷಧಿ (ಆಂಟಿಬಯಾಟಿಕ್ಸ್) ಬಳಸಿ - ಲೀಟರ್‌ಗೆ 10mg.",
            "prevention": "ನೀರನ್ನು ಸ್ವಚ್ಛವಾಗಿಡಿ. ಹೆಚ್ಚು ಮೀನುಗಳನ್ನು ಒಟ್ಟಿಗೆ ಇಡಬೇಡಿ. ಗಾಯಗೊಂಡ ಮೀನನ್ನು ತಕ್ಷಣ ಚಿಕಿತ್ಸೆ ನೀಡಿ.",
            "urgency": "ಮಧ್ಯಮ",
            "temperature_range": "20-35°C",
            "temperature_risk": "ಬೆಚ್ಚಿನ, ಕೊಳಕು ನೀರಿನಲ್ಲಿ ಹೆಚ್ಚಿನ ಅಪಾಯ",
            "susceptible_fish": ["Catfish", "Tilapia", "Common Carp", "Pangasius"],
            "resistant_fish": []
        },
        "hi": {
            "name": "फिन सड़न (डैमेज)",
            "symptoms": ["फिन क्षति", "फिन किनारे सफेद", "फटे हुए फिन", "फिन के आधार पर लालिमा"],
            "symptom_weights": {"फिन क्षति": 2, "फिन किनारे सफेद": 2, "फटे हुए फिन": 2, "फिन के आधार पर लालिमा": 3},
            "treatment": "तुरंत पानी साफ करें। पशु चिकित्सक की दुकान से इन्फेक्शन दवाई (एंटीबायोटिक) लें - प्रति लीटर 10mg।",
            "prevention": "पानी साफ रखें। बहुत सारी मछलियां एक साथ न रखें। घायल मछली का तुरंत इलाज करें।",
            "urgency": "मध्यम",
            "temperature_range": "20-35°C",
            "temperature_risk": "गर्म, गंदे पानी में अधिक जोखिम",
            "susceptible_fish": ["Catfish", "Tilapia", "Common Carp", "Pangasius"],
            "resistant_fish": []
        }
    },
    "dropsy": {
        "en": {
            "name": "Swollen Belly Disease (Dropsy)",
            "symptoms": ["swollen belly", "pinecone scales", "bulging eyes", "lethargy"],
            "symptom_weights": {"swollen belly": 2, "pinecone scales": 3, "bulging eyes": 2, "lethargy": 1},
            "treatment": "Separate sick fish. Use special salt bath (Epsom salt 1-3g per liter for 10 min). Give infection medicine.",
            "prevention": "Keep water very clean. Don't stress the fish. Keep new fish separate for few days.",
            "urgency": "High",
            "temperature_range": "18-32°C",
            "temperature_risk": "Higher risk in poor water conditions",
            "susceptible_fish": ["Common Carp", "Goldfish", "Catfish"],
            "resistant_fish": ["Tilapia", "Trout"]
        },
        "kn": {
            "name": "ಉಬ್ಬಿದ ಹೊಟ್ಟೆ ರೋಗ",
            "symptoms": ["ಉಬ್ಬಿದ ಹೊಟ್ಟೆ", "ಅನನಸ ಸುಕ್ಕು", "ಉಬ್ಬಿದ ಕಣ್ಣುಗಳು", "ಆಲಸ್ಯ"],
            "symptom_weights": {"ಉಬ್ಬಿದ ಹೊಟ್ಟೆ": 2, "ಅನನಸ ಸುಕ್ಕು": 3, "ಉಬ್ಬಿದ ಕಣ್ಣುಗಳು": 2, "ಆಲಸ್ಯ": 1},
            "treatment": "ಅನಾರೋಗ್ಯದ ಮೀನನ್ನು ಪ್ರತ್ಯೇಕಿಸಿ. ವಿಶೇಷ ಉಪ್ಪು ಸ್ನಾನ ಬಳಸಿ (ಎಪ್ಸಮ್ ಉಪ್ಪು 1-3g ಪ್ರತಿ ಲೀಟರ್ 10 ನಿಮಿಷ). ಸೋಂಕು ಔಷಧಿ ನೀಡಿ.",
            "prevention": "ನೀರನ್ನು ತುಂಬಾ ಸ್ವಚ್ಛವಾಗಿಡಿ. ಮೀನನ್ನು ಒತ್ತಡಕ್ಕೆ ಒಳಗಾಗಬೇಡಿ. ಹೊಸ ಮೀನನ್ನು ಕೆಲವು ದಿನ ಪ್ರತ್ಯೇಕವಾಗಿಡಿ.",
            "urgency": "ಹೆಚ್ಚು",
            "temperature_range": "18-32°C",
            "temperature_risk": "ಕೆಟ್ಟ ನೀರಿನ ಸ್ಥಿತಿಯಲ್ಲಿ ಹೆಚ್ಚಿನ ಅಪಾಯ",
            "susceptible_fish": ["Common Carp", "Goldfish", "Catfish"],
            "resistant_fish": ["Tilapia", "Trout"]
        },
        "hi": {
            "name": "पेट फूलने का रोग",
            "symptoms": ["सूजा हुआ पेट", "अनानास जैसी तराजू", "उभरी हुई आंखें", "सुस्ती"],
            "symptom_weights": {"सूजा हुआ पेट": 2, "अनानास जैसी तराजू": 3, "उभरी हुई आंखें": 2, "सुस्ती": 1},
            "treatment": "बीमार मछली को अलग करें। खास नमक स्नान करें (एप्सम नमक 1-3g प्रति लीटर 10 मिनट)। इन्फेक्शन दवाई दें।",
            "prevention": "पानी बहुत साफ रखें। मछली पर तनाव न दें। नई मछली को कुछ दिन अलग रखें।",
            "urgency": "उच्च",
            "temperature_range": "18-32°C",
            "temperature_risk": "खराब पानी की स्थिति में अधिक जोखिम",
            "susceptible_fish": ["Common Carp", "Goldfish", "Catfish"],
            "resistant_fish": ["Tilapia", "Trout"]
        }
    },
    "gill_flukes": {
        "en": {
            "name": "Gill Worms",
            "symptoms": ["rapid breathing", "gill inflammation", "flashing", "mucus on gills"],
            "symptom_weights": {"rapid breathing": 1, "gill inflammation": 3, "flashing": 2, "mucus on gills": 2},
            "treatment": "Use worm medicine from fish shop (praziquantel 2-4mg per liter). Turn on air pumps more.",
            "prevention": "Keep new fish separate for few days. Change water regularly. Keep water in good condition.",
            "urgency": "High",
            "temperature_range": "15-30°C",
            "temperature_risk": "Higher risk in warm water with poor oxygen",
            "susceptible_fish": ["Catfish", "Tilapia", "Common Carp", "Rohu", "Mrigal"],
            "resistant_fish": []
        },
        "kn": {
            "name": "ಗಿಲ್ ಹುಳುಗಳು",
            "symptoms": ["ವೇಗವಾದ ಉಸಿರಾಟ", "ಗಿಲ್ ಸೋಂಕು", "ಫ್ಲ್ಯಾಶಿಂಗ್", "ಗಿಲ್ಸ್ ಮೇಲೆ ಶ್ಲೇಷ್ಮ"],
            "symptom_weights": {"ವೇಗವಾದ ಉಸಿರಾಟ": 1, "ಗಿಲ್ ಸೋಂಕು": 3, "ಫ್ಲ್ಯಾಶಿಂಗ್": 2, "ಗಿಲ್ಸ್ ಮೇಲೆ ಶ್ಲೇಷ್ಮ": 2},
            "treatment": "ಮೀನಿನ ಅಂಗಡಿಯಿಂದ ಹುಳು ಔಷಧಿ ಬಳಸಿ (ಪ್ರಾಜಿಕ್ವಾಂಟೆಲ್ 2-4mg ಪ್ರತಿ ಲೀಟರ್). ಹವೆ ಪಂಪ್ ಹೆಚ್ಚು ಚಲಾಯಿಸಿ.",
            "prevention": "ಹೊಸ ಮೀನುಗಳನ್ನು ಕೆಲವು ದಿನ ಪ್ರತ್ಯೇಕವಾಗಿಡಿ. ನಿಯಮಿತವಾಗಿ ನೀರು ಬದಲಾಯಿಸಿ. ನೀರನ್ನು ಒಳ್ಳೆಯ ಸ್ಥಿತಿಯಲ್ಲಿ ಇಡಿ.",
            "urgency": "ಹೆಚ್ಚು",
            "temperature_range": "15-30°C",
            "temperature_risk": "ಕಡಿಮೆ ಆಮ್ಲಜನಕದ ಬೆಚ್ಚಿನ ನೀರಿನಲ್ಲಿ ಹೆಚ್ಚಿನ ಅಪಾಯ",
            "susceptible_fish": ["Catfish", "Tilapia", "Common Carp", "Rohu", "Mrigal"],
            "resistant_fish": []
        },
        "hi": {
            "name": "गिल कीड़े",
            "symptoms": ["तेज सांस", "गिल सूजन", "झपटना", "गिल्स पर श्लेष्मा"],
            "symptom_weights": {"तेज सांस": 1, "गिल सूजन": 3, "झपटना": 2, "गिल्स पर श्लेष्मा": 2},
            "treatment": "मछली की दुकान से कीड़े की दवाई लें (प्राजिक्वांटेल 2-4mg प्रति लीटर)। हवा के पंप ज्यादा चलाएं।",
            "prevention": "नई मछली को कुछ दिन अलग रखें। नियमित पानी बदलें। पानी को अच्छी स्थिति में रखें।",
            "urgency": "उच्च",
            "temperature_range": "15-30°C",
            "temperature_risk": "कम ऑक्सीजन वाले गर्म पानी में अधिक जोखिम",
            "susceptible_fish": ["Catfish", "Tilapia", "Common Carp", "Rohu", "Mrigal"],
            "resistant_fish": []
        }
    },
    "columnaris": {
        "en": {
            "name": "Columnaris (Mouth Fungus)",
            "symptoms": ["white patches on mouth", "frayed fins", "white spots on gills", "loss of appetite"],
            "symptom_weights": {"white patches on mouth": 3, "frayed fins": 2, "white spots on gills": 2, "loss of appetite": 1},
            "treatment": "Use antibiotic medicine (oxytetracycline) from vet shop. Improve water quality immediately.",
            "prevention": "Maintain good water quality. Avoid overcrowding. Remove dead fish quickly.",
            "urgency": "High",
            "temperature_range": "25-30°C",
            "temperature_risk": "Highest risk above 25°C",
            "susceptible_fish": ["Catfish", "Tilapia", "Common Carp", "Pangasius"],
            "resistant_fish": ["Trout"]
        },
        "kn": {
            "name": "ಕಾಲಮ್ನಾರಿಸ್ (ಬಾಯಿ ಶಿಲೀಂಧ್ರ)",
            "symptoms": ["ಬಾಯಿಯಲ್ಲಿ ಬಿಳಿ ಪ್ಯಾಚ್‌ಗಳು", "ಹರಿದ ಫಿನ್ಸ್", "ಗಿಲ್ಸ್‌ನಲ್ಲಿ ಬಿಳಿ ಕಲೆಗಳು", "ಹಸಿವು ಕಡಿಮೆ"],
            "symptom_weights": {"ಬಾಯಿಯಲ್ಲಿ ಬಿಳಿ ಪ್ಯಾಚ್‌ಗಳು": 3, "ಹರಿದ ಫಿನ್ಸ್": 2, "ಗಿಲ್ಸ್‌ನಲ್ಲಿ ಬಿಳಿ ಕಲೆಗಳು": 2, "ಹಸಿವು ಕಡಿಮೆ": 1},
            "treatment": "ಪಶು ವೈದ್ಯ ಅಂಗಡಿಯಿಂದ ಆಂಟಿಬಯಾಟಿಕ್ (ಆಕ್ಸಿಟೆಟ್ರಾಸೈಕ್ಲಿನ್) ಬಳಸಿ. ತಕ್ಷಣ ನೀರಿನ ಗುಣಮಟ್ಟವನ್ನು ಸುಧಾರಿಸಿ.",
            "prevention": "ಒಳ್ಳೆಯ ನೀರಿನ ಗುಣಮಟ್ಟವನ್ನು ಕಾಪಾಡಿ. ಹೆಚ್ಚು ಮೀನುಗಳನ್ನು ಇಡಬೇಡಿ. ಸತ್ತ ಮೀನುಗಳನ್ನು ತಕ್ಷಣ ತೆಗೆದುಹಾಕಿ.",
            "urgency": "ಹೆಚ್ಚು",
            "temperature_range": "25-30°C",
            "temperature_risk": "25°C ಮೇಲೆ ಅತ್ಯಧಿಕ ಅಪಾಯ",
            "susceptible_fish": ["Catfish", "Tilapia", "Common Carp", "Pangasius"],
            "resistant_fish": ["Trout"]
        },
        "hi": {
            "name": "कॉलमनेरिस (मुंह फंगस)",
            "symptoms": ["मुंह पर सफेद धब्बे", "फटे हुए फिन", "गिल्स पर सफेद धब्बे", "भूख कम लगना"],
            "symptom_weights": {"मुंह पर सफेद धब्बे": 3, "फटे हुए फिन": 2, "गिल्स पर सफेद धब्बे": 2, "भूख कम लगना": 1},
            "treatment": "पशु चिकित्सक की दुकान से एंटीबायोटिक (ऑक्सीटेट्रासाइक्लिन) लें। तुरंत पानी की गुणवत्ता सुधारें।",
            "prevention": "पानी की अच्छी गुणवत्ता बनाए रखें। भीड़ से बचें। मरी हुई मछली को तुरंत हटा दें।",
            "urgency": "उच्च",
            "temperature_range": "25-30°C",
            "temperature_risk": "25°C से ऊपर सबसे अधिक जोखिम",
            "susceptible_fish": ["Catfish", "Tilapia", "Common Carp", "Pangasius"],
            "resistant_fish": ["Trout"]
        }
    },
    "bacterial_tail_rot": {
        "en": {
            "name": "Bacterial Tail Rot",
            "symptoms": ["tail damage", "tail edges white", "milky appearance", "red streaks"],
            "symptom_weights": {"tail damage": 2, "tail edges white": 2, "milky appearance": 3, "red streaks": 2},
            "treatment": "Use antibiotic treatment. Clean water and add salt (1 tablespoon per 20 liters).",
            "prevention": "Avoid overcrowding. Keep water clean. Remove aggressive fish.",
            "urgency": "Medium",
            "temperature_range": "20-32°C",
            "temperature_risk": "Higher in warm, dirty water",
            "susceptible_fish": ["Common Carp", "Goldfish", "Tilapia"],
            "resistant_fish": []
        },
        "kn": {
            "name": "ಬ್ಯಾಕ್ಟೀರಿಯಲ್ ಬಾಲ ಸಡನ್",
            "symptoms": ["ಬಾಲ ಹಾನಿ", "ಬಾಲ ಅಂಚುಗಳು ಬಿಳಿ", "ಹಾಲಿನಂತಹ ನೋಟ", "ಕೆಂಪು ರೇಖೆಗಳು"],
            "symptom_weights": {"ಬಾಲ ಹಾನಿ": 2, "ಬಾಲ ಅಂಚುಗಳು ಬಿಳಿ": 2, "ಹಾಲಿನಂತಹ ನೋಟ": 3, "ಕೆಂಪು ರೇಖೆಗಳು": 2},
            "treatment": "ಆಂಟಿಬಯಾಟಿಕ್ ಚಿಕಿತ್ಸೆ ಬಳಸಿ. ನೀರನ್ನು ಶುದ್ಧಗೊಳಿಸಿ ಮತ್ತು ಉಪ್ಪು ಸೇರಿಸಿ (20 ಲೀಟರ್‌ಗೆ 1 ಚಮಚ).",
            "prevention": "ಹೆಚ್ಚು ಮೀನುಗಳನ್ನು ಇಡಬೇಡಿ. ನೀರನ್ನು ಸ್ವಚ್ಛವಾಗಿಡಿ. ಆಕ್ರಮಣಕಾರಿ ಮೀನುಗಳನ್ನು ತೆಗೆದುಹಾಕಿ.",
            "urgency": "ಮಧ್ಯಮ",
            "temperature_range": "20-32°C",
            "temperature_risk": "ಬೆಚ್ಚಿನ, ಕೊಳಕು ನೀರಿನಲ್ಲಿ ಹೆಚ್ಚಿನ",
            "susceptible_fish": ["Common Carp", "Goldfish", "Tilapia"],
            "resistant_fish": []
        },
        "hi": {
            "name": "बैक्टीरियल पूंछ सड़न",
            "symptoms": ["पूंछ क्षति", "पूंछ किनारे सफेद", "दूधिया दिखावट", "लाल धारियां"],
            "symptom_weights": {"पूंछ क्षति": 2, "पूंछ किनारे सफेद": 2, "दूधिया दिखावट": 3, "लाल धारियां": 2},
            "treatment": "एंटीबायोटिक उपचार करें। पानी साफ करें और नमक डालें (20 लीटर में 1 चम्मच)।",
            "prevention": "भीड़ से बचें। पानी साफ रखें। आक्रामक मछली हटाएं।",
            "urgency": "मध्यम",
            "temperature_range": "20-32°C",
            "temperature_risk": "गर्म, गंदे पानी में अधिक",
            "susceptible_fish": ["Common Carp", "Goldfish", "Tilapia"],
            "resistant_fish": []
        }
    },
    "velvet": {
        "en": {
            "name": "Velvet Disease",
            "symptoms": ["gold dust appearance", "clamped fins", "rubbing against objects", "rapid breathing"],
            "symptom_weights": {"gold dust appearance": 3, "clamped fins": 2, "rubbing against objects": 2, "rapid breathing": 1},
            "treatment": "Darken the tank for 3 days. Use copper-based medicine. Increase aeration.",
            "prevention": "Quarantine new fish. Maintain stable water conditions. Avoid stress.",
            "urgency": "High",
            "temperature_range": "22-28°C",
            "temperature_risk": "Higher in warm water",
            "susceptible_fish": ["Tilapia", "Guppies", "Bettas"],
            "resistant_fish": ["Catfish", "Common Carp"]
        },
        "kn": {
            "name": "ವೆಲ್ವೆಟ್ ರೋಗ",
            "symptoms": ["ಚಿನ್ನದ ಧೂಳಿನಂತಹ ನೋಟ", "ಒತ್ತಲಾದ ಫಿನ್ಸ್", "ವಸ್ತುಗಳಿಗೆ ಉರಚಿಕೊಳ್ಳುವುದು", "ವೇಗವಾದ ಉಸಿರಾಟ"],
            "symptom_weights": {"ಚಿನ್ನದ ಧೂಳಿನಂತಹ ನೋಟ": 3, "ಒತ್ತಲಾದ ಫಿನ್ಸ್": 2, "ವಸ್ತುಗಳಿಗೆ ಉರಚಿಕೊಳ್ಳುವುದು": 2, "ವೇಗವಾದ ಉಸಿರಾಟ": 1},
            "treatment": "3 ದಿನಗಳ ಕಾಲ ಟ್ಯಾಂಕ್ ಅನ್ನು ಕತ್ತಲಾಗಿಸಿ. ತಾಮ್ರ-ಆಧಾರಿತ ಔಷಧಿ ಬಳಸಿ. ಗಾಳಿಯಾಡಿಕೆಯನ್ನು ಹೆಚ್ಚಿಸಿ.",
            "prevention": "ಹೊಸ ಮೀನುಗಳನ್ನು ಪ್ರತ್ಯೇಕಿಸಿ. ಸ್ಥಿರವಾದ ನೀರಿನ ಸ್ಥಿತಿಯನ್ನು ಕಾಪಾಡಿ. ಒತ್ತಡವನ್ನು ತಪ್ಪಿಸಿ.",
            "urgency": "ಹೆಚ್ಚು",
            "temperature_range": "22-28°C",
            "temperature_risk": "ಬೆಚ್ಚಿನ ನೀರಿನಲ್ಲಿ ಹೆಚ್ಚಿನ",
            "susceptible_fish": ["Tilapia", "Guppies", "Bettas"],
            "resistant_fish": ["Catfish", "Common Carp"]
        },
        "hi": {
            "name": "वेलवेट रोग",
            "symptoms": ["सोने की धूल जैसा दिखावट", "फंसी हुई फिन", "वस्तुओं पर रगड़ना", "तेज सांस"],
            "symptom_weights": {"सोने की धूल जैसा दिखावट": 3, "फंसी हुई फिन": 2, "वस्तुओं पर रगड़ना": 2, "तेज सांस": 1},
            "treatment": "3 दिनों के लिए टैंक को अंधेरे में रखें। तांबे वाली दवाई डालें। हवा बढ़ाएं।",
            "prevention": "नई मछली को अलग रखें। स्थिर पानी की स्थिति बनाए रखें। तनाव से बचें।",
            "urgency": "उच्च",
            "temperature_range": "22-28°C",
            "temperature_risk": "गर्म पानी में अधिक",
            "susceptible_fish": ["Tilapia", "Guppies", "Bettas"],
            "resistant_fish": ["Catfish", "Common Carp"]
        }
    }
}

SYMPTOM_MAP = {
    "white spots": "ich", "spots": "ich", "scratching": "ich", "rubbing against objects": "ich", "rapid breathing": ["ich", "gill_flukes"],
    "torn fins": "fin_rot", "fin damage": "fin_rot", "white edges": "fin_rot", "fin edges white": "fin_rot", "redness at fin base": "fin_rot",
    "swollen belly": "dropsy", "pinecone scales": "dropsy", "bulging eyes": "dropsy", "lethargy": "dropsy",
    "red gills": "gill_flukes", "gill inflammation": "gill_flukes", "flashing": "gill_flukes", "mucus on gills": "gill_flukes",
    "mucus on body": "columnaris", "white patches on mouth": "columnaris", "frayed fins": "columnaris", "white spots on gills": "columnaris",
    "not eating": "dropsy", "loss of appetite": "columnaris",
    "tail damage": "bacterial_tail_rot", "tail edges white": "bacterial_tail_rot", "milky appearance": "bacterial_tail_rot", "red streaks": "bacterial_tail_rot",
    "gold dust appearance": "velvet", "clamped fins": "velvet", "gold dust": "velvet"
}

GENERAL_ADVICE = {
    "en": "Finding problems early is very important. Separate sick fish, keep water clean, and talk to a fish expert if fish get worse.",
    "kn": "ತ್ವರಿತ ಪತ್ತೆ ತುಂಬಾ ಮುಖ್ಯ. ಅನಾರೋಗ್ಯದ ಮೀನನ್ನು ಪ್ರತ್ಯೇಕಿಸಿ, ನೀರನ್ನು ಸ್ವಚ್ಛವಾಗಿಡಿ, ಮತ್ತು ಪರಿಸ್ಥಿತಿ ಕೆಟ್ಟರೆ ಮೀನಿನ ತಜ್ಞರನ್ನು ಸಂಪರ್ಕಿಸಿ.",
    "hi": "जल्दी समस्या पता लगाना बहुत जरूरी है। बीमार मछली को अलग करें, पानी साफ रखें, और अगर मछली और बीमार हो तो मछली पालन विशेषज्ञ से बात करें।"
}

@router.post("/diagnose", response_model=DiseaseResponse)
async def diagnose_disease(request: SymptomRequest):
    try:
        detected_diseases = {}
        
        # Weighted symptom matching
        for symptom in request.symptoms:
            symptom_lower = symptom.lower()
            mapped = SYMPTOM_MAP.get(symptom_lower)
            if mapped:
                if isinstance(mapped, list):
                    for disease in mapped:
                        # Get weight for this symptom-disease pair
                        disease_info = DISEASE_DATABASE.get(disease, {}).get(request.language, DISEASE_DATABASE.get(disease, {}).get("en", {}))
                        symptom_weights = disease_info.get("symptom_weights", {})
                        weight = symptom_weights.get(symptom_lower, 1)
                        detected_diseases[disease] = detected_diseases.get(disease, 0) + weight
                else:
                    disease_info = DISEASE_DATABASE.get(mapped, {}).get(request.language, DISEASE_DATABASE.get(mapped, {}).get("en", {}))
                    symptom_weights = disease_info.get("symptom_weights", {})
                    weight = symptom_weights.get(symptom_lower, 1)
                    detected_diseases[mapped] = detected_diseases.get(mapped, 0) + weight
        
        # Apply fish type susceptibility modifier
        if request.fish_type:
            for disease_key in list(detected_diseases.keys()):
                disease_info = DISEASE_DATABASE.get(disease_key, {}).get(request.language, DISEASE_DATABASE.get(disease_key, {}).get("en", {}))
                susceptible_fish = disease_info.get("susceptible_fish", [])
                resistant_fish = disease_info.get("resistant_fish", [])
                
                if request.fish_type in susceptible_fish:
                    detected_diseases[disease_key] *= 1.5  # Increase score for susceptible fish
                elif request.fish_type in resistant_fish:
                    detected_diseases[disease_key] *= 0.5  # Decrease score for resistant fish
        
        # Apply temperature context modifier
        if request.water_temperature:
            for disease_key in list(detected_diseases.keys()):
                disease_info = DISEASE_DATABASE.get(disease_key, {}).get(request.language, DISEASE_DATABASE.get(disease_key, {}).get("en", {}))
                temp_range = disease_info.get("temperature_range", "")
                
                if temp_range:
                    try:
                        min_temp, max_temp = map(float, temp_range.replace("°C", "").split("-"))
                        if min_temp <= request.water_temperature <= max_temp:
                            detected_diseases[disease_key] *= 1.3  # Increase score if in optimal temp range
                    except:
                        pass
        
        diagnosis = []
        for disease_key, score in sorted(detected_diseases.items(), key=lambda x: x[1], reverse=True):
            disease_info = DISEASE_DATABASE.get(disease_key, {}).get(request.language, DISEASE_DATABASE[disease_key]["en"])
            
            # Calculate probability based on weighted score
            if score >= 6:
                probability = "Very High"
            elif score >= 4:
                probability = "High"
            elif score >= 2:
                probability = "Medium"
            else:
                probability = "Low"
            
            if request.language == "kn":
                if score >= 6:
                    probability = "ತುಂಬಾ ಹೆಚ್ಚು"
                elif score >= 4:
                    probability = "ಹೆಚ್ಚು"
                elif score >= 2:
                    probability = "ಮಧ್ಯಮ"
                else:
                    probability = "ಕಡಿಮೆ"
            elif request.language == "hi":
                if score >= 6:
                    probability = "बहुत उच्च"
                elif score >= 4:
                    probability = "उच्च"
                elif score >= 2:
                    probability = "मध्यम"
                else:
                    probability = "कम"
            
            diagnosis.append(DiseaseInfo(
                name=disease_info["name"],
                probability=probability,
                symptoms=disease_info["symptoms"],
                treatment=disease_info["treatment"],
                prevention=disease_info["prevention"],
                urgency=disease_info["urgency"]
            ))
        
        if not diagnosis:
            diagnosis.append(DiseaseInfo(
                name="Unknown Condition" if request.language == "en" else "ಅಜ್ಞಾತ ಪರಿಸ್ಥಿತಿ" if request.language == "kn" else "अज्ञात स्थिति",
                probability="Unknown" if request.language == "en" else "ಅಜ್ಞಾತ" if request.language == "kn" else "अज्ञात",
                symptoms=request.symptoms,
                treatment="Please consult an aquaculture expert immediately. Provide detailed water parameters and fish behavior observations." if request.language == "en" else "ದಯವಿಟ್ಟು ತಕ್ಷಣ aquaculture ತಜ್ಞರನ್ನು ಸಂಪರ್ಕಿಸಿ." if request.language == "kn" else "कृपया तुरंत एक्वाकल्चर विशेषज्ञ से परामर्श करें।",
                prevention="Regular monitoring and water testing can prevent many diseases." if request.language == "en" else "ನಿಯಮಿತ ಮೇಲ್ವಿಚಾರಣೆ ಮತ್ತು ನೀರಿನ ಪರೀಕ್ಷೆ ಹಲವಾರು ರೋಗಗಳನ್ನು ತಪ್ಪಿಸುತ್ತದೆ." if request.language == "kn" else "नियमित निगरानी और पानी जांच कई बीमारियों को रोक सकती है।",
                urgency="Medium" if request.language == "en" else "ಮಧ್ಯಮ" if request.language == "kn" else "मध्यम"
            ))
        
        return DiseaseResponse(
            diagnosis=diagnosis,
            general_advice=GENERAL_ADVICE.get(request.language, GENERAL_ADVICE["en"])
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/symptoms")
async def get_symptoms(language: str = "en"):
    symptoms = {
        "en": ["White spots", "Scratching", "Rubbing against objects", "Rapid breathing", 
               "Fin damage", "Torn fins", "Fin edges white", "Redness at fin base",
               "Swollen belly", "Pinecone scales", "Bulging eyes", "Lethargy",
               "Gill inflammation", "Flashing", "Mucus on gills",
               "White patches on mouth", "Frayed fins", "White spots on gills", "Loss of appetite",
               "Tail damage", "Tail edges white", "Milky appearance", "Red streaks",
               "Gold dust appearance", "Clamped fins"],
        "kn": ["ಬಿಳಿ ಕಲೆ", "ಗೀಚುವುದು", "ವಸ್ತುಗಳಿಗೆ ಉರಚಿಕೊಳ್ಳುವುದು", "ವೇಗವಾದ ಉಸಿರಾಟ",
               "ಫಿನ್ ಹಾನಿ", "ಇರಕ್ಕಲಾದ ಫಿನ್", "ಫಿನ್ ಅಂಚುಗಳು ಬಿಳಿ", "ಫಿನ್ ಮೂಲದಲ್ಲಿ ಕೆಂಪು",
               "ಉಬ್ಬಿದ ಹೊಟ್ಟೆ", "ಅನನಸ ಸುಕ್ಕು", "ಉಬ್ಬಿದ ಕಣ್ಣುಗಳು", "ಆಲಸ್ಯ",
               "ಗಿಲ್ ಸೋಂಕು", "ಫ್ಲ್ಯಾಶಿಂಗ್", "ಗಿಲ್ಸ್ ಮೇಲೆ ಶ್ಲೇಷ್ಮ",
               "ಬಾಯಿಯಲ್ಲಿ ಬಿಳಿ ಪ್ಯಾಚ್‌ಗಳು", "ಹರಿದ ಫಿನ್ಸ್", "ಗಿಲ್ಸ್‌ನಲ್ಲಿ ಬಿಳಿ ಕಲೆಗಳು", "ಹಸಿವು ಕಡಿಮೆ",
               "ಬಾಲ ಹಾನಿ", "ಬಾಲ ಅಂಚುಗಳು ಬಿಳಿ", "ಹಾಲಿನಂತಹ ನೋಟ", "ಕೆಂಪು ರೇಖೆಗಳು",
               "ಚಿನ್ನದ ಧೂಳಿನಂತಹ ನೋಟ", "ಒತ್ತಲಾದ ಫಿನ್ಸ್"],
        "hi": ["सफेद धब्बे", "खुजली", "वस्तुओं पर रगड़ना", "तेज सांस",
               "फिन क्षति", "फटे हुए फिन", "फिन किनारे सफेद", "फिन के आधार पर लालिमा",
               "सूजा हुआ पेट", "अनानास जैसी तराजू", "उभरी हुई आंखें", "सुस्ती",
               "गिल सूजन", "झपटना", "गिल्स पर श्लेष्मा",
               "मुंह पर सफेद धब्बे", "फटे हुए फिन", "गिल्स पर सफेद धब्बे", "भूख कम लगना",
               "पूंछ क्षति", "पूंछ किनारे सफेद", "दूधिया दिखावट", "लाल धारियां",
               "सोने की धूल जैसा दिखावट", "फंसी हुई फिन"]
    }
    return {"symptoms": symptoms.get(language, symptoms["en"])}

@router.get("/fish-types")
async def get_fish_types():
    return {
        "fish_types": [
            "Catfish", "Tilapia", "Rohu", "Mrigal", "Grass Carp",
            "Common Carp", "Silver Carp", "Pangasius", "Trout", "Other"
        ]
    }

@router.post("/analyze-image")
async def analyze_disease_image(
    file: UploadFile = File(...),
    language: str = Form("en"),
    fish_type: Optional[str] = Form(None)
):
    """
    Analyze fish disease from uploaded image using ML model
    """
    try:
        # Validate file type
        allowed_types = ['image/jpeg', 'image/png', 'image/jpg', 'image/webp']
        if file.content_type not in allowed_types:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid file type. Allowed: {', '.join(allowed_types)}"
            )

        # Read image bytes
        contents = await file.read()

        # Validate file size (max 10MB)
        if len(contents) > 10 * 1024 * 1024:
            raise HTTPException(
                status_code=400,
                detail="File too large. Maximum size is 10MB"
            )

        # Analyze image using ML model
        result = analyze_image(contents, language)

        if not result['success']:
            raise HTTPException(status_code=500, detail=result.get('error', 'Analysis failed'))

        # Filter predictions based on species compatibility
        if fish_type:
            # Get species-specific diseases from ML model
            from ..ml_model import DISEASE_INFO
            
            # Filter out shrimp-specific diseases if analyzing fish
            primary_disease = result.get('primary_diagnosis', {})
            disease_class = primary_disease.get('disease_class', '')
            
            if disease_class:
                disease_info = DISEASE_INFO.get(disease_class, {}).get(language, 
                    DISEASE_INFO.get(disease_class, {}).get('en', {}))
                disease_species = disease_info.get('species', 'fish')
                
                # If disease is shrimp-specific but we're analyzing fish, skip to next prediction
                if disease_species == 'shrimp' and fish_type.lower() != 'shrimp':
                    alternative_diagnoses = result.get('alternative_diagnoses', [])
                    if alternative_diagnoses:
                        # Use the first alternative diagnosis
                        alt_disease = alternative_diagnoses[0]
                        # Find the disease class for this alternative
                        for pred in result.get('predictions', []):
                            if pred['disease_name'] == alt_disease['disease_name']:
                                alt_disease_class = pred['disease_class']
                                alt_disease_info = DISEASE_INFO.get(alt_disease_class, {}).get(language,
                                    DISEASE_INFO.get(alt_disease_class, {}).get('en', {}))
                                
                                result['primary_diagnosis'] = {
                                    'disease_name': alt_disease['disease_name'],
                                    'disease_class': alt_disease_class,
                                    'confidence': alt_disease['confidence'],
                                    'is_reliable': alt_disease['confidence'] >= alt_disease_info.get('confidence_threshold', 0.7),
                                    'description': alt_disease_info.get('description', ''),
                                    'severity': alt_disease_info.get('severity', 'Unknown'),
                                    'contagious': alt_disease_info.get('contagious', False),
                                    'treatment': alt_disease_info.get('treatment', ''),
                                    'confidence_threshold': alt_disease_info.get('confidence_threshold', 0.7)
                                }
                                result['recommendation'] = {
                                    'status': 'positive_identification',
                                    'message': f"Possible disease detected ({alt_disease['confidence']:.1%} confidence)",
                                    'action': 'treatment_recommended',
                                    'treatment': alt_disease_info.get('treatment', 'Consult an expert')
                                }
                                break
                
                # If disease is fish-specific but we're analyzing shrimp, check for shrimp-specific white spot
                if disease_species == 'fish' and fish_type.lower() == 'shrimp' and 'white_spot' in disease_class:
                    # For shrimp with white spots, show WSSV instead of Ich
                    wssv_info = DISEASE_INFO.get('wssv_shrimp', {}).get(language,
                        DISEASE_INFO.get('wssv_shrimp', {}).get('en', {}))
                    
                    result['primary_diagnosis'] = {
                        'disease_name': wssv_info.get('name', 'White Spot Syndrome Virus (WSSV) - Shrimp'),
                        'disease_class': 'wssv_shrimp',
                        'confidence': primary_disease.get('confidence', 0.7),
                        'is_reliable': primary_disease.get('confidence', 0.7) >= wssv_info.get('confidence_threshold', 0.75),
                        'description': wssv_info.get('description', ''),
                        'severity': wssv_info.get('severity', 'Critical'),
                        'contagious': wssv_info.get('contagious', True),
                        'treatment': wssv_info.get('treatment', ''),
                        'confidence_threshold': wssv_info.get('confidence_threshold', 0.75)
                    }
                    result['recommendation'] = {
                        'status': 'positive_identification',
                        'message': f"Possible disease detected ({primary_disease.get('confidence', 0.7):.1%} confidence)",
                        'action': 'treatment_recommended',
                        'treatment': wssv_info.get('treatment', 'Consult an expert')
                    }

        # Add additional context
        result['uploaded_file'] = {
            'filename': file.filename,
            'content_type': file.content_type,
            'size_bytes': len(contents)
        }

        if fish_type:
            result['fish_type'] = fish_type

        return result

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/ml-model/status")
async def ml_model_status():
    """Get ML model status and information"""
    try:
        status = get_model_status()
        return {
            "status": "ready" if status['model_exists'] else "not_initialized",
            "model_info": status
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/ml-model/diseases")
async def ml_detectable_diseases(language: str = "en"):
    """Get list of diseases detectable by the ML model"""
    try:
        diseases = get_available_diseases(language)
        return {
            "count": len(diseases),
            "diseases": diseases
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/combined-diagnosis")
async def combined_diagnosis(
    file: UploadFile = File(None),
    symptoms: str = Form("[]"),
    fish_type: str = Form(...),
    water_temperature: Optional[float] = Form(None),
    language: str = Form("en")
):
    """
    Combined diagnosis using both image analysis and symptoms
    """
    import json

    try:
        image_result = None
        symptom_result = None

        # Analyze image if provided
        if file and file.filename:
            allowed_types = ['image/jpeg', 'image/png', 'image/jpg', 'image/webp']
            if file.content_type in allowed_types:
                contents = await file.read()
                if len(contents) <= 10 * 1024 * 1024:
                    image_result = analyze_image(contents, language)

        # Process symptoms if provided
        try:
            symptom_list = json.loads(symptoms)
            if symptom_list and len(symptom_list) > 0:
                # Use existing symptom-based logic
                from ..routers.disease import DISEASE_DATABASE, SYMPTOM_MAP, GENERAL_ADVICE

                detected_diseases = {}
                for symptom in symptom_list:
                    symptom_lower = symptom.lower()
                    mapped = SYMPTOM_MAP.get(symptom_lower)
                    if mapped:
                        if isinstance(mapped, list):
                            for disease in mapped:
                                detected_diseases[disease] = detected_diseases.get(disease, 0) + 1
                        else:
                            detected_diseases[mapped] = detected_diseases.get(mapped, 0) + 1

                symptom_diagnoses = []
                for disease_key, count in sorted(detected_diseases.items(), key=lambda x: x[1], reverse=True):
                    disease_info = DISEASE_DATABASE.get(disease_key, {}).get(language, DISEASE_DATABASE[disease_key]["en"])
                    probability = "High" if count >= 2 else "Medium"
                    if language == "kn":
                        probability = "ಹೆಚ್ಚು" if count >= 2 else "ಮಧ್ಯಮ"
                    elif language == "hi":
                        probability = "उच्च" if count >= 2 else "मध्यम"

                    symptom_diagnoses.append({
                        "name": disease_info["name"],
                        "probability": probability,
                        "symptoms": disease_info["symptoms"],
                        "treatment": disease_info["treatment"],
                        "prevention": disease_info["prevention"],
                        "urgency": disease_info["urgency"]
                    })

                symptom_result = {
                    "diagnosis": symptom_diagnoses,
                    "general_advice": GENERAL_ADVICE.get(language, GENERAL_ADVICE["en"])
                }
        except:
            pass

        # Combine results
        return {
            "image_analysis": image_result,
            "symptom_analysis": symptom_result,
            "fish_type": fish_type,
            "water_temperature": water_temperature,
            "language": language,
            "recommendation": generate_combined_recommendation(image_result, symptom_result, language)
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

def generate_combined_recommendation(image_result, symptom_result, language):
    """Generate a combined recommendation based on both analyses"""

    recommendations = {
        "en": {
            "both_agree": "Both photo check and symptoms show the same problem. We are very sure. Follow the suggested medicine advice.",
            "conflict": "Photo check and symptoms show different problems. Please talk to a fish expert to know exactly what's wrong.",
            "image_only": "Based on photo check, medicine is suggested. Watch your fish closely.",
            "symptoms_only": "Based on what you see, follow the suggested medicine advice.",
            "inconclusive": "We cannot be sure what is wrong. Please give more details or talk to a fish expert."
        },
        "kn": {
            "both_agree": "ಫೋಟೋ ಪರಿಶೀಲನೆ ಮತ್ತು ಲಕ್ಷಣಗಳು ಒಂದೇ ಸಮಸ್ಯೆಯನ್ನು ತೋರಿಸುತ್ತವೆ. ನಮಗೆ ಖಚಿತವಾಗಿ ಗೊತ್ತು. ಸೂಚಿಸಿದ ಔಷಧಿ ಸಲಹೆಯನ್ನು ಅನುಸರಿಸಿ.",
            "conflict": "ಫೋಟೋ ಪರಿಶೀಲನೆ ಮತ್ತು ಲಕ್ಷಣಗಳು ವಿಭಿನ್ನ ಸಮಸ್ಯೆಗಳನ್ನು ತೋರಿಸುತ್ತವೆ. ನಿಖರವಾಗಿ ಏನು ತಪ್ಪು ಎಂದು ತಿಳಿಯಲು ಮೀನಿನ ತಜ್ಞರನ್ನು ಸಂಪರ್ಕಿಸಿ.",
            "image_only": "ಫೋಟೋ ಪರಿಶೀಲನೆಯನ್ನು ಆಧರಿಸಿ, ಔಷಧಿ ಸೂಚಿಸಲಾಗಿದೆ. ನಿಮ್ಮ ಮೀನನ್ನು ಗಮನವಿಟ್ಟು ನೋಡಿ.",
            "symptoms_only": "ನೀವು ನೋಡುವುದನ್ನು ಆಧರಿಸಿ, ಸೂಚಿಸಿದ ಔಷಧಿ ಸಲಹೆಯನ್ನು ಅನುಸರಿಸಿ.",
            "inconclusive": "ಏನು ತಪ್ಪು ಎಂದು ನಮಗೆ ಖಚಿತವಾಗಿ ಗೊತ್ತಿಲ್ಲ. ದಯವಿಟ್ಟು ಹೆಚ್ಚಿನ ವಿವರಗಳನ್ನು ನೀಡಿ ಅಥವಾ ಮೀನಿನ ತಜ್ಞರನ್ನು ಸಂಪರ್ಕಿಸಿ."
        },
        "hi": {
            "both_agree": "फोटो चेक और लक्षण दोनों एक ही समस्या दिखाते हैं। हमें पूरा यकीन है। दवाई की सलाह मानें।",
            "conflict": "फोटो चेक और लक्षण अलग-अलग समस्या दिखाते हैं। ठीक से पता लगाने के लिए मछली पालन विशेषज्ञ से बात करें।",
            "image_only": "फोटो चेक के आधार पर, दवाई सुझाई गई है। मछली पर नजर रखें।",
            "symptoms_only": "जो आपने देखा है उसके आधार पर, दवाई की सलाह मानें।",
            "inconclusive": "हमें पक्का नहीं पता क्या गड़बड़ है। कृपया और जानकारी दें या मछली पालन विशेषज्ञ से बात करें।"
        }
    }

    rec = recommendations.get(language, recommendations["en"])

    if image_result and symptom_result:
        # Check if they agree
        if image_result.get('success') and symptom_result.get('diagnosis'):
            image_disease = image_result.get('primary_diagnosis', {}).get('disease_name', '')
            symptom_disease = symptom_result['diagnosis'][0]['name'] if symptom_result['diagnosis'] else ''

            # Simple string matching for agreement
            if image_disease and symptom_disease and (image_disease in symptom_disease or symptom_disease in image_disease):
                return {"type": "both_agree", "message": rec["both_agree"], "confidence": "high"}
            else:
                return {"type": "conflict", "message": rec["conflict"], "confidence": "low"}

    elif image_result and image_result.get('success'):
        return {"type": "image_only", "message": rec["image_only"], "confidence": image_result.get('primary_diagnosis', {}).get('confidence', 0)}

    elif symptom_result and symptom_result.get('diagnosis'):
        return {"type": "symptoms_only", "message": rec["symptoms_only"], "confidence": "medium"}

    return {"type": "inconclusive", "message": rec["inconclusive"], "confidence": "low"}
