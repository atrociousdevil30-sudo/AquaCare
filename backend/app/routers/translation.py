"""
Real-time Translation API
Supports multiple translation providers with fallback
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, Dict
import httpx
import os
import json
from datetime import datetime, timedelta

router = APIRouter()

# Cache for translations (in-memory with TTL)
translation_cache = {}
CACHE_TTL = 3600  # 1 hour

class TranslateRequest(BaseModel):
    text: str
    target_language: str  # Language code: te, ta, ml, etc.
    source_language: Optional[str] = "en"

class TranslateResponse(BaseModel):
    original_text: str
    translated_text: str
    source_language: str
    target_language: str
    provider: str
    cached: bool

# Language mappings
LANGUAGE_CODES = {
    "en": "English",
    "kn": "Kannada",
    "hi": "Hindi",
    "te": "Telugu",
    "ta": "Tamil",
    "ml": "Malayalam",
    "bn": "Bengali",
    "mr": "Marathi",
    "gu": "Gujarati",
    "pa": "Punjabi"
}

# Default translations for common aquaculture terms (fallback)
DEFAULT_TRANSLATIONS = {
    "te": {
        "common": {
            "home": "హోమ్",
            "ai_advisor": "AI సలహాదారు",
            "disease_check": "వ్యాధి పరీక్ష",
            "feeding": "ఆహారం",
            "water_quality": "నీటి నాణ్యత",
            "dashboard": "డాష్బోర్డ్",
            "submit": "సమర్పించండి",
            "cancel": "రద్దు చేయండి",
            "next": "తదుపరి",
            "back": "వెనుక",
            "calculate": "లెక్కించండి",
            "analyze": "విశ్లేషించండి",
            "result": "ఫలితం",
            "loading": "లోడ్ అవుతోంది...",
            "error": "లోపం",
            "success": "విజయవంతం",
            "warning": "హెచ్చరిక",
            "info": "సమాచారం",
            "optional": "ఐచ్ఛికం",
            "required": "అవసరం"
        },
        "feeding": {
            "smart_feeding_planner": "స్మార్ట్ ఫీడింగ్ ప్లానర్",
            "calculate_optimal": "అత్యుత్తమ పెరుగుదల కోసం ఫీడింగ్ షెడ్యూల్ మరియు మొత్తాలను లెక్కించండి",
            "step1_title": "మీ చేప రకాన్ని ఎంచుకోండి",
            "step1_desc": "మీరు సాగు చేస్తున్న చేపపై నొక్కండి",
            "step2_title": "మౌలిక సమాచారం",
            "step2_desc": "మీ చెరువు గురించి వివరాలను పూరించండి",
            "step3_title": "సూక్ష్మ సర్దుబాటు (ఐచ్ఛికం)",
            "fish_age": "మీ చేపలు ఎంత పాతవి?",
            "fish_count": "ఎన్ని చేపలు?",
            "pond_size": "చెరువు పరిమాణం?",
            "water_temp": "నీటి ఉష్ణోగ్రత",
            "fish_weight": "సగటు చేప బరువు",
            "daily_feed": "రోజువారీ ఆహారం",
            "times_per_day": "రోజుకు సార్లు",
            "feed_type": "సిఫార్సు చేసిన ఫీడ్ రకం",
            "special_instructions": "ప్రత్యేక సూచనలు",
            "weekly_schedule": "వారపు షెడ్యూల్"
        },
        "disease": {
            "disease_detection": "వ్యాధి గుర్తింపు & నిర్ధారణ",
            "describe_symptoms": "తక్షణ వ్యాధి గుర్తింపు మరియు చికిత్స సిఫార్సుల కోసం లక్షణాలను వివరించండి",
            "photo_analyzer": "AI ఫోటో ఎనలైజర్",
            "upload_photo": "ప్రభావిత చేప యొక్క స్పష్టమైన ఫోటోను అప్‌లోడ్ చేయండి",
            "select_symptoms": "లక్షణాలను ఎంచుకోండి",
            "diagnose": "నిర్ధారణ",
            "treatment": "చికిత్స",
            "prevention": "నివారణ",
            "urgency": "తీవ్రత",
            "high": "ఎక్కువ",
            "medium": "మధ్యస్థం",
            "low": "తక్కువ"
        },
        "water": {
            "water_quality": "నీటి నాణ్యత విశ్లేషణ",
            "monitor_parameters": "ఆరోగ్యకరమైన చేప పెరుగుదల కోసం నీటి పరామితులను పర్యవేక్షించండి",
            "ph_level": "pH మట్టం",
            "temperature": "ఉష్ణోగ్రత",
            "dissolved_oxygen": "కరిగిన ఆక్సిజన్",
            "ammonia": "అమ్మోనియా",
            "overall_status": "మొత్తం స్థితి",
            "optimal": "అనుకూలం",
            "warning": "హెచ్చరిక",
            "critical": "తీవ్రమైన"
        }
    },
    "ta": {
        "common": {
            "home": "முகப்பு",
            "ai_advisor": "AI ஆலோசகர்",
            "disease_check": "நோய் சோதனை",
            "feeding": "உணவு",
            "water_quality": "நீர் தரம்",
            "dashboard": "டாஷ்போர்டு",
            "submit": "சமர்ப்பிக்க",
            "cancel": "ரத்து செய்",
            "next": "அடுத்து",
            "back": "பின் செல்",
            "calculate": "கணக்கிடு",
            "analyze": "பகுப்பாய்வு",
            "result": "முடிவு",
            "loading": "ஏற்றுகிறது...",
            "error": "பிழை",
            "success": "வெற்றி",
            "warning": "எச்சரிக்கை",
            "info": "தகவல்",
            "optional": "விருப்பமான",
            "required": "தேவை"
        },
        "feeding": {
            "smart_feeding_planner": "ஸ்மார்ட் ஃபீடிங் திட்டமிடுபவர்",
            "calculate_optimal": "சிறந்த வளர்ச்சிக்கு ஃபீடிங் அட்டவணை மற்றும் அளவுகளைக் கணக்கிடுங்கள்",
            "step1_title": "உங்கள் மீன் வகையைத் தேர்ந்தெடுக்கவும்",
            "step1_desc": "நீங்கள் வளர்க்கும் மீனைத் தட்டவும்",
            "step2_title": "அடிப்படை தகவல்",
            "step2_desc": "உங்கள் குளம் பற்றிய விவரங்களை நிரப்பவும்",
            "step3_title": "நுண் சரிசெய்தல் (விருப்பமானது)",
            "fish_age": "உங்கள் மீன் எவ்வளவு பழையவை?",
            "fish_count": "எத்தனை மீன்கள்?",
            "pond_size": "குளம் அளவு?",
            "water_temp": "நீர் வெப்பநிலை",
            "fish_weight": "சராசரி மீன் எடை",
            "daily_feed": "தினசரி உணவு",
            "times_per_day": "ஒரு நாளைக்கு முறை",
            "feed_type": "பரிந்துரைக்கப்பட்ட ஃபீட் வகை",
            "special_instructions": "சிறப்பு அறிவுறுத்தல்கள்",
            "weekly_schedule": "வாராந்திர அட்டவணை"
        },
        "disease": {
            "disease_detection": "நோய் கண்டறிதல் & கண்டறிதல்",
            "describe_symptoms": "உடனடி நோய் கண்டறிதல் மற்றும் சிகிச்சை பரிந்துரைகளுக்கு அறிகுறிகளை விவரிக்கவும்",
            "photo_analyzer": "AI புகைப்பட பகுப்பாய்வாளர்",
            "upload_photo": "பாதிக்கப்பட்ட மீனின் தெளிவான புகைப்படத்தை பதிவேற்றவும்",
            "select_symptoms": "அறிகுறிகளைத் தேர்ந்தெடுக்கவும்",
            "diagnose": "கண்டறியவும்",
            "treatment": "சிகிச்சை",
            "prevention": "தடுப்பு",
            "urgency": "அவசரம்",
            "high": "அதிகம்",
            "medium": "நடுத்தரம்",
            "low": "குறைவு"
        },
        "water": {
            "water_quality": "நீர் தர பகுப்பாய்வு",
            "monitor_parameters": "ஆரோக்கியமான மீன் வளர்ச்சிக்கான நீர் அளவுருக்களைக் கண்காணிக்கவும்",
            "ph_level": "pH அளவு",
            "temperature": "வெப்பநிலை",
            "dissolved_oxygen": "கரைந்த ஆக்ஸிஜன்",
            "ammonia": "அம்மோனியா",
            "overall_status": "மொத்த நிலை",
            "optimal": "உகந்த",
            "warning": "எச்சரிக்கை",
            "critical": "குறிப்பிடத்தக்க"
        }
    },
    "ml": {
        "common": {
            "home": "ഹോം",
            "ai_advisor": "AI ഉപദേശകൻ",
            "disease_check": "രോഗ പരിശോധന",
            "feeding": "ഭക്ഷണം",
            "water_quality": "വെള്ള ഗുണനിലവാരം",
            "dashboard": "ഡാഷ്ബോർഡ്",
            "submit": "സമർപ്പിക്കുക",
            "cancel": "റദ്ദാക്കുക",
            "next": "അടുത്തത്",
            "back": "പിന്നോട്ട്",
            "calculate": "കണക്കാക്കുക",
            "analyze": "വിശകലനം ചെയ്യുക",
            "result": "ഫലം",
            "loading": "ലോഡ് ചെയ്യുന്നു...",
            "error": "പിശക്",
            "success": "വിജയം",
            "warning": "മുന്നറിയിപ്പ്",
            "info": "വിവരം",
            "optional": "ഐച്ഛികം",
            "required": "അപേക്ഷിതം"
        },
        "feeding": {
            "smart_feeding_planner": "സ്മാർട്ട് ഫീഡിംഗ് പ്ലാനർ",
            "calculate_optimal": "ഉത്തമ വളർച്ചയ്ക്കുള്ള ഫീഡിംഗ് ഷെഡ്യൂളും അളവുകളും കണക്കാക്കുക",
            "step1_title": "നിങ്ങളുടെ മത്സ്യ തരം തിരഞ്ഞെടുക്കുക",
            "step1_desc": "നിങ്ങൾ കൃഷി ചെയ്യുന്ന മത്സ്യത്തിലുള്ള ടാപ്പ് ചെയ്യുക",
            "step2_title": "അടിസ്ഥാന വിവരം",
            "step2_desc": "നിങ്ങളുടെ തടാകത്തെക്കുറിച്ചുള്ള വിശദാംശങ്ങൾ പൂരിപ്പിക്കുക",
            "step3_title": "സൂക്ഷ്മ ക്രമീകരണം (ഐച്ഛികം)",
            "fish_age": "നിങ്ങളുടെ മത്സ്യം എത്ര പഴയതാണ്?",
            "fish_count": "എത്ര മത്സ്യം?",
            "pond_size": "തടാക വലുപ്പം?",
            "water_temp": "വെള്ളത്തിന്റെ താപനില",
            "fish_weight": "ശരാശരി മത്സ്യ ഭാരം",
            "daily_feed": "ദൈനംദിന ഭക്ഷണം",
            "times_per_day": "ദിവസത്തിലുള്ള തവണകൾ",
            "feed_type": "ശുപാർശ ചെയ്ത ഫീഡ് തരം",
            "special_instructions": "പ്രത്യേക നിർദ്ദേശങ്ങൾ",
            "weekly_schedule": "ആഴ്ച്ചാ ഷെഡ്യൂൾ"
        },
        "disease": {
            "disease_detection": "രോഗ തിരിച്ചറിയൽ & രോഗനിർണയം",
            "describe_symptoms": "ഉടൻ രോഗ തിരിച്ചറിയലിനും ചികിത്സാ ശുപാർശകൾക്കുമായി ലക്ഷണങ്ങൾ വിവരിക്കുക",
            "photo_analyzer": "AI ഫോട്ടോ അനലൈസർ",
            "upload_photo": "ബാധിത മത്സ്യത്തിന്റെ വ്യക്തമായ ഫോട്ടോ അപ്‌ലോഡ് ചെയ്യുക",
            "select_symptoms": "ലക്ഷണങ്ങൾ തിരഞ്ഞെടുക്കുക",
            "diagnose": "രോഗനിർണയം",
            "treatment": "ചികിത്സ",
            "prevention": "തടയൽ",
            "urgency": "അടിയന്തരാവസ്ഥ",
            "high": "ഉയർന്ന",
            "medium": "ഇടത്തരം",
            "low": "കുറവ്"
        },
        "water": {
            "water_quality": "വെള്ള ഗുണനിലവാര വിശകലനം",
            "monitor_parameters": "ആരോഗ്യകരമായ മത്സ്യ വളർച്ചയ്ക്ക് വെള്ള പാരാമീറ്ററുകൾ നിരീക്ഷിക്കുക",
            "ph_level": "pH നില",
            "temperature": "താപനില",
            "dissolved_oxygen": "ദ്രവീഭവിച്ച ഓക്സിജൻ",
            "ammonia": "അമ്മോണിയ",
            "overall_status": "മൊത്തം നില",
            "optimal": "ഉത്തമം",
            "warning": "മുന്നറിയിപ്പ്",
            "critical": "ഗൗരവമായ"
        }
    }
}

def get_cached_translation(text: str, target_lang: str, source_lang: str = "en") -> Optional[str]:
    """Get translation from cache if available and not expired"""
    cache_key = f"{source_lang}:{target_lang}:{text}"
    if cache_key in translation_cache:
        cached = translation_cache[cache_key]
        if cached["timestamp"] + timedelta(seconds=CACHE_TTL) > datetime.now():
            return cached["translation"]
        else:
            del translation_cache[cache_key]
    return None

def set_cached_translation(text: str, target_lang: str, translation: str, source_lang: str = "en"):
    """Store translation in cache"""
    cache_key = f"{source_lang}:{target_lang}:{text}"
    translation_cache[cache_key] = {
        "translation": translation,
        "timestamp": datetime.now()
    }

def get_default_translation(text: str, target_lang: str) -> Optional[str]:
    """Get translation from default dictionary"""
    # Normalize the text
    text_key = text.lower().replace(" ", "_").replace("(", "").replace(")", "").replace("-", "_")

    # Try exact match first
    if target_lang in DEFAULT_TRANSLATIONS:
        for category in DEFAULT_TRANSLATIONS[target_lang].values():
            if text_key in category:
                return category[text_key]

    return None

@router.post("/translate", response_model=TranslateResponse)
async def translate_text(request: TranslateRequest):
    """
    Translate text to target language
    Uses default dictionary first, can be extended to use external APIs
    """
    try:
        # Check cache first
        cached = get_cached_translation(request.text, request.target_language, request.source_language)
        if cached:
            return TranslateResponse(
                original_text=request.text,
                translated_text=cached,
                source_language=request.source_language,
                target_language=request.target_language,
                provider="cache",
                cached=True
            )

        # Check default translations
        default = get_default_translation(request.text, request.target_language)
        if default:
            set_cached_translation(request.text, request.target_language, default, request.source_language)
            return TranslateResponse(
                original_text=request.text,
                translated_text=default,
                source_language=request.source_language,
                target_language=request.target_language,
                provider="default_dictionary",
                cached=False
            )

        # If not in defaults, return original with note (can be extended to use Google Translate API)
        return TranslateResponse(
            original_text=request.text,
            translated_text=request.text,  # Fallback to original
            source_language=request.source_language,
            target_language=request.target_language,
            provider="fallback_original",
            cached=False
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/translate-batch")
async def translate_batch(texts: list[str], target_language: str, source_language: str = "en"):
    """Translate multiple texts at once"""
    results = []
    for text in texts:
        request = TranslateRequest(
            text=text,
            target_language=target_language,
            source_language=source_language
        )
        try:
            response = await translate_text(request)
            results.append({
                "original": text,
                "translated": response.translated_text,
                "success": True
            })
        except Exception as e:
            results.append({
                "original": text,
                "translated": text,
                "success": False,
                "error": str(e)
            })
    return {"translations": results, "target_language": target_language}

@router.get("/languages")
async def get_supported_languages():
    """Get list of supported languages"""
    return {
        "languages": [
            {"code": code, "name": name, "native_name": get_native_name(code)}
            for code, name in LANGUAGE_CODES.items()
        ]
    }

def get_native_name(code: str) -> str:
    """Get native name for language code"""
    native_names = {
        "en": "English",
        "kn": "ಕನ್ನಡ",
        "hi": "हिंदी",
        "te": "తెలుగు",
        "ta": "தமிழ்",
        "ml": "മലയാളം",
        "bn": "বাংলা",
        "mr": "मराठी",
        "gu": "ગુજરાતી",
        "pa": "ਪੰਜਾਬੀ"
    }
    return native_names.get(code, code)

@router.get("/translate-page/{page_name}")
async def get_page_translations(page_name: str, language: str):
    """Get all translations for a specific page in a language"""
    if language not in DEFAULT_TRANSLATIONS:
        raise HTTPException(status_code=404, detail=f"Language {language} not supported")

    translations = {}

    # Get common translations
    translations.update(DEFAULT_TRANSLATIONS[language].get("common", {}))

    # Get page-specific translations
    if page_name in DEFAULT_TRANSLATIONS[language]:
        translations.update(DEFAULT_TRANSLATIONS[language][page_name])

    return {
        "page": page_name,
        "language": language,
        "translations": translations
    }
