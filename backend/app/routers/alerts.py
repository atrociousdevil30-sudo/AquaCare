from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

router = APIRouter()

class AlertConfig(BaseModel):
    farmer_id: str
    alert_types: List[str]
    notification_methods: List[str]
    language: str = "en"

class Alert(BaseModel):
    alert_id: str
    type: str
    severity: str
    message: str
    pond_id: Optional[str]
    timestamp: str
    acknowledged: bool

ACTIVE_ALERTS = []
ALERT_CONFIGS = {}

ALERT_MESSAGES = {
    "en": {
        "low_oxygen": "CRITICAL: Low oxygen detected in {pond}. Start aerators immediately!",
        "high_ammonia": "WARNING: Ammonia levels elevated in {pond}. Reduce feeding and check filtration.",
        "ph_spike": "WARNING: pH imbalance detected in {pond}. Check water source and additives.",
        "temperature_drop": "ALERT: Temperature dropped significantly in {pond}. Monitor fish behavior.",
        "feeding_reminder": "REMINDER: Time to feed fish in {pond}. Daily feed: {amount}kg",
        "disease_risk": "WARNING: Conditions favor disease in {pond}. Increase monitoring.",
        "water_change": "REMINDER: Schedule water change for {pond}. Last changed: {days} days ago"
    },
    "kn": {
        "low_oxygen": "ಘನೋರಾ: {pond} ನಲ್ಲಿ ಕಡಿಮೆ ಆಕ್ಸಿಜನ್ ಪತ್ತೆ. ತಕ್ಷಣ ಹವೆ ಸಾಧನಗಳನ್ನು ಪ್ರಾರಂಭಿಸಿ!",
        "high_ammonia": "ಎಚ್ಚರಿಕೆ: {pond} ನಲ್ಲಿ ಅಮೋನಿಯಾ ಮಟ್ಟಗಳು ಹೆಚ್ಚಿವೆ. ತಿನಿಸುವಿಕೆ ಕಡಿಮೆ ಮಾಡಿ ಮತ್ತು ಶೋಧನೆ ಪರಿಶೀಲಿಸಿ.",
        "ph_spike": "ಎಚ್ಚರಿಕೆ: {pond} ನಲ್ಲಿ pH ಅಸಮತೋಲನ ಪತ್ತೆ. ನೀರಿನ ಮೂಲ ಮತ್ತು additives ಪರಿಶೀಲಿಸಿ.",
        "temperature_drop": "ಎಚ್ಚರಿಕೆ: {pond} ನಲ್ಲಿ ತಾಪಮಾನ ಗಮನಾರ್ಹವಾಗಿ ಕಡಿಮೆಯಾಗಿದೆ. ಮೀನಿನ ನಡವಳಿಕೆಯನ್ನು ಮೇಲ್ವಿಚಾರಣೆ ಮಾಡಿ.",
        "feeding_reminder": "ನೆನಪಿಸುವಿಕೆ: {pond} ನಲ್ಲಿ ಮೀನುಗಳಿಗೆ ತಿನಿಸುವ ಸಮಯ. ದೈನಂದಿನ ತಿನಿಸು: {amount}kg",
        "disease_risk": "ಎಚ್ಚರಿಕೆ: {pond} ನಲ್ಲಿ ರೋಗಕ್ಕೆ ಅನುಕೂಲಕರ ಪರಿಸ್ಥಿತಿ. ಮೇಲ್ವಿಚಾರಣೆಯನ್ನು ಹೆಚ್ಚಿಸಿ.",
        "water_change": "ನೆನಪಿಸುವಿಕೆ: {pond} ಗೆ ನೀರಿನ ಬದಲಾವಣೆ ನಿಗದಿಪಡಿಸಿ. ಕೊನೆಯ ಬದಲಾವಣೆ: {days} ದಿನಗಳ ಹಿಂದೆ"
    },
    "hi": {
        "low_oxygen": "गंभीर: {pond} में कम ऑक्सीजन का पता चला। तुरंत एरेटर शुरू करें!",
        "high_ammonia": "चेतावनी: {pond} में अमोनिया का स्तर बढ़ा। खिलाने में कमी करें और फिल्ट्रेशन जांचें।",
        "ph_spike": "चेतावनी: {pond} में pH असंतुलन का पता चला। पानी के स्रोत और additives जांचें।",
        "temperature_drop": "अलर्ट: {pond} में तापमान में गिरावट। मछली के व्यवहार की निगरानी करें।",
        "feeding_reminder": "रिमाइंडर: {pond} में मछली खिलाने का समय। दैनिक चारा: {amount}kg",
        "disease_risk": "चेतावनी: {pond} में रोग के अनुकूल परिस्थितियां। निगरानी बढ़ाएं।",
        "water_change": "रिमाइंडर: {pond} के लिए पानी बदलने का समय निर्धारित करें। आखिरी बदलाव: {days} दिन पहले"
    }
}

@router.get("/active/{farmer_id}")
async def get_active_alerts(farmer_id: str, language: str = "en"):
    try:
        user_alerts = [a for a in ACTIVE_ALERTS if a.get("farmer_id") == farmer_id and not a.get("acknowledged")]
        return {
            "count": len(user_alerts),
            "critical": len([a for a in user_alerts if a["severity"] == "critical"]),
            "warning": len([a for a in user_alerts if a["severity"] == "warning"]),
            "info": len([a for a in user_alerts if a["severity"] == "info"]),
            "alerts": user_alerts
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/acknowledge/{alert_id}")
async def acknowledge_alert(alert_id: str):
    try:
        for alert in ACTIVE_ALERTS:
            if alert["alert_id"] == alert_id:
                alert["acknowledged"] = True
                return {"success": True, "message": "Alert acknowledged"}
        raise HTTPException(status_code=404, detail="Alert not found")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/configure")
async def configure_alerts(config: AlertConfig):
    try:
        ALERT_CONFIGS[config.farmer_id] = {
            "alert_types": config.alert_types,
            "notification_methods": config.notification_methods,
            "language": config.language,
            "configured_at": datetime.now().isoformat()
        }
        return {
            "success": True,
            "config": ALERT_CONFIGS[config.farmer_id]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/config/{farmer_id}")
async def get_alert_config(farmer_id: str):
    try:
        config = ALERT_CONFIGS.get(farmer_id, {
            "alert_types": ["water_quality", "feeding", "disease", "weather"],
            "notification_methods": ["app"],
            "language": "en"
        })
        return {"config": config}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/trigger")
async def trigger_alert(alert_type: str, pond_id: str, farmer_id: str, details: dict = None):
    try:
        language = ALERT_CONFIGS.get(farmer_id, {}).get("language", "en")
        messages = ALERT_MESSAGES.get(language, ALERT_MESSAGES["en"])
        
        message_template = messages.get(alert_type, "New alert for {pond}")
        message = message_template.format(pond=pond_id, **(details or {}))
        
        severity_map = {
            "low_oxygen": "critical",
            "high_ammonia": "warning",
            "ph_spike": "warning",
            "temperature_drop": "warning",
            "feeding_reminder": "info",
            "disease_risk": "warning",
            "water_change": "info"
        }
        
        new_alert = {
            "alert_id": f"alt_{len(ACTIVE_ALERTS) + 1:03d}",
            "type": alert_type,
            "severity": severity_map.get(alert_type, "info"),
            "message": message,
            "pond_id": pond_id,
            "farmer_id": farmer_id,
            "timestamp": datetime.now().isoformat(),
            "acknowledged": False
        }
        
        ACTIVE_ALERTS.append(new_alert)
        return {"success": True, "alert": new_alert}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/types")
async def get_alert_types():
    return {
        "alert_types": [
            {"id": "low_oxygen", "name": "Low Oxygen Alert", "severity": "critical"},
            {"id": "high_ammonia", "name": "High Ammonia Warning", "severity": "warning"},
            {"id": "ph_spike", "name": "pH Imbalance", "severity": "warning"},
            {"id": "temperature_drop", "name": "Temperature Alert", "severity": "warning"},
            {"id": "feeding_reminder", "name": "Feeding Reminder", "severity": "info"},
            {"id": "disease_risk", "name": "Disease Risk Alert", "severity": "warning"},
            {"id": "water_change", "name": "Water Change Reminder", "severity": "info"}
        ]
    }
