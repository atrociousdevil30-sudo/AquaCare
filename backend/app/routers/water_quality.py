from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional

router = APIRouter()

class WaterQualityRequest(BaseModel):
    ph: float
    temperature: float
    dissolved_oxygen: Optional[float] = None
    ammonia: float = 0
    nitrite: float = 0
    nitrate: float = 0
    turbidity: Optional[float] = None
    fish_type: str = "Mixed"
    language: str = "en"

class WaterQualityResponse(BaseModel):
    overall_status: str
    ph_analysis: dict
    temperature_analysis: dict
    oxygen_analysis: dict
    ammonia_analysis: dict
    recommendations: list
    priority_actions: list

OPTIMAL_RANGES = {
    "Catfish": {"ph": (6.5, 8.5), "temp": (20, 30), "do": (4.0, 100), "ammonia": (0, 0.1)},
    "Tilapia": {"ph": (6.5, 9.0), "temp": (22, 32), "do": (4.0, 100), "ammonia": (0, 0.1)},
    "Rohu": {"ph": (6.5, 8.5), "temp": (18, 32), "do": (4.0, 100), "ammonia": (0, 0.1)},
    "Mrigal": {"ph": (6.5, 8.5), "temp": (18, 32), "do": (4.0, 100), "ammonia": (0, 0.1)},
    "Grass Carp": {"ph": (6.5, 9.0), "temp": (20, 28), "do": (4.0, 100), "ammonia": (0, 0.1)},
    "Common Carp": {"ph": (6.5, 9.0), "temp": (18, 30), "do": (4.0, 100), "ammonia": (0, 0.1)},
    "Silver Carp": {"ph": (6.5, 9.0), "temp": (18, 30), "do": (4.0, 100), "ammonia": (0, 0.1)},
    "Pangasius": {"ph": (6.5, 8.5), "temp": (24, 32), "do": (3.0, 100), "ammonia": (0, 0.2)},
    "Trout": {"ph": (6.5, 8.5), "temp": (10, 18), "do": (6.0, 100), "ammonia": (0, 0.05)},
    "Mixed": {"ph": (6.5, 8.5), "temp": (20, 30), "do": (5.0, 100), "ammonia": (0, 0.1)}
}

MESSAGES = {
    "en": {
        "status": {"excellent": "Excellent", "good": "Good", "warning": "Warning", "critical": "Critical"},
        "ph": {
            "low": "Water is too sour (pH low). Add lime (chuna) at 50-100 kg per acre to balance it.",
            "high": "Water is too sweet/alkaline (pH high). Change some water and add cow dung or leaves.",
            "optimal": "Water acidity is good. Keep checking regularly."
        },
        "temp": {
            "low": "Temperature is too low. Fish metabolism will be reduced. Reduce feeding.",
            "high": "Temperature is too high. Risk of oxygen depletion. Increase aeration immediately.",
            "optimal": "Temperature is optimal for fish growth and activity."
        },
        "oxygen": {
            "critical": "URGENT: Fish cannot breathe! Turn on aerators (air pumps) immediately or they will die!",
            "low": "Air in water is low. Start aerators or change some water.",
            "optimal": "Fish have enough air to breathe. Good!"
        },
        "ammonia": {
            "toxic": "DANGER: Too much fish waste poison! Change half the water immediately or fish will get sick!",
            "elevated": "Fish waste poison is building up. Feed less and change some water.",
            "safe": "Fish waste poison level is safe. Good!"
        }
    },
    "kn": {
        "status": {"excellent": "ಅತ್ಯುತ್ತಮ", "good": "ಒಳ್ಳೆಯದು", "warning": "ಎಚ್ಚರಿಕೆ", "critical": "ಘನೋರಾ"},
        "ph": {
            "low": "ನೀರು ತುಂಬಾ ಹುಳಿ (pH ಕಡಿಮೆ). ಸಮತೋಲನಕ್ಕಾಗಿ 50-100 kg ಬೂದಿ ಸೇರಿಸಿ.",
            "high": "ನೀರು ತುಂಬಾ ಸಿಹಿ/ಕ್ಷಾರ (pH ಹೆಚ್ಚು). ಕೆಲವು ನೀರು ಬದಲಾಯಿಸಿ ಮತ್ತು ಸಗಣಿ ಅಥವಾ ಎಲೆಗಳನ್ನು ಸೇರಿಸಿ.",
            "optimal": "ನೀರಿನ ಆಮ್ಲತೆ ಒಳ್ಳೆಯದಾಗಿದೆ. ನಿಯಮಿತವಾಗಿ ಪರಿಶೀಲಿಸುತ್ತಿರಿ."
        },
        "temp": {
            "low": "ತಾಪಮಾನ ತುಂಬಾ ಕಡಿಮೆ. ಮೀನಿನ ಚಯಾಪಚಯ ಕಡಿಮೆಯಾಗುತ್ತದೆ. ತಿನಿಸುವಿಕೆ ಕಡಿಮೆ ಮಾಡಿ.",
            "high": "ತಾಪಮಾನ ತುಂಬಾ ಹೆಚ್ಚು. ಆಕ್ಸಿಜನ್ ಕೊರತೆಯ ಅಪಾಯ. ತಕ್ಷಣ ಹವೆಯನ್ನು ಹೆಚ್ಚಿಸಿ.",
            "optimal": "ತಾಪಮಾನ ಮೀನಿನ ಬೆಳವಣಿಗೆ ಮತ್ತು ಚಟುವಟಿಕೆಗೆ ಇdeal ಆಗಿದೆ."
        },
        "oxygen": {
            "critical": "ತುರ್ತು: ಮೀನುಗಳು ಶ್ವಾಸಕ್ಕೆ ಸಾಧ್ಯವಿಲ್ಲ! ತಕ್ಷಣ ಹವೆ ಸಾಧನಗಳನ್ನು (ಏರೇಟರ್) ಆನ್ ಮಾಡಿ ಅಥವಾ ಅವು ಸಾಯುತ್ತವ!",
            "low": "ನೀರಿನಲ್ಲಿ ಗಾಳಿ ಕಡಿಮೆ. ಏರೇಟರ್ ಪ್ರಾರಂಭಿಸಿ ಅಥವಾ ಕೆಲವು ನೀರು ಬದಲಾಯಿಸಿ.",
            "optimal": "ಮೀನುಗಳಿಗೆ ಶ್ವಾಸಕ್ಕೆ ಸಾಕಷ್ಟು ಗಾಳಿ ಇದೆ. ಒಳ್ಳೆಯದು!"
        },
        "ammonia": {
            "toxic": "ಅಪಾಯ: ತುಂಬಾ ಮೀನಿನ ತ್ಯಾಜ್ಯ ವಿಷ! ತಕ್ಷಣ ಅರ್ಧ ನೀರು ಬದಲಾಯಿಸಿ ಅಥವಾ ಮೀನು ಅನಾರೋಗ್ಯಕ್ಕೆ ಒಳಗಾಗುತ್ತದೆ!",
            "elevated": "ಮೀನಿನ ತ್ಯಾಜ್ಯ ವಿಷ ಹೆಚ್ಚಳವಾಗುತ್ತಿದೆ. ಕಡಿಮೆ ತಿನಿಸಿ ಮತ್ತು ಕೆಲವು ನೀರು ಬದಲಾಯಿಸಿ.",
            "safe": "ಮೀನಿನ ತ್ಯಾಜ್ಯ ವಿಷ ಮಟ್ಟ ಸುರಕ್ಷಿತವಾಗಿದೆ. ಒಳ್ಳೆಯದು!"
        }
    },
    "hi": {
        "status": {"excellent": "उत्कृष्ट", "good": "अच्छा", "warning": "चेतावनी", "critical": "गंभीर"},
        "ph": {
            "low": "पानी बहुत खट्टा है (pH कम)। संतुलन के लिए 50-100 kg चूना डालें।",
            "high": "पानी बहुत मीठा/क्षारीय है (pH अधिक)। कुछ पानी बदलें और गोबर या पत्ते डालें।",
            "optimal": "पानी की अम्लता अच्छी है। नियमित जांच करते रहें।"
        },
        "temp": {
            "low": "तापमान बहुत कम है। मछली का चयापचय कम होगा। खिलाने में कमी करें।",
            "high": "तापमान बहुत अधिक है। ऑक्सीजन की कमी का खतरा। तुरंत वेंटिलेशन बढ़ाएं।",
            "optimal": "तापमान मछली की वृद्धि और गतिविधि के लिए इष्टतम है।"
        },
        "oxygen": {
            "critical": "तुरंत: मछलियां सांस नहीं ले पा रहीं! तुरंत एरेटर (हवा पंप) चालू करें वरना मर जाएंगी!",
            "low": "पानी में हवा कम है। एरेटर चालू करें या कुछ पानी बदलें।",
            "optimal": "मछलियों को सांस लेने के लिए काफी हवा है। अच्छा!"
        },
        "ammonia": {
            "toxic": "खतरा: बहुत ज्यादा मछली की गंदगी जहर! तुरंत आधा पानी बदलें वरना मछली बीमार हो जाएगी!",
            "elevated": "मछली की गंदगी जहर बढ़ रहा है। कम खिलाएं और कुछ पानी बदलें।",
            "safe": "मछली की गंदगी जहर का स्तर सुरक्षित है। अच्छा!"
        }
    }
}

@router.post("/analyze", response_model=WaterQualityResponse)
async def analyze_water_quality(request: WaterQualityRequest):
    try:
        fish_type = request.fish_type if request.fish_type in OPTIMAL_RANGES else "Mixed"
        ranges = OPTIMAL_RANGES[fish_type]
        msg = MESSAGES.get(request.language, MESSAGES["en"])
        
        issues = []
        priority_actions = []
        
        ph_min, ph_max = ranges["ph"]
        if request.ph < ph_min:
            ph_status = "low"
            ph_message = msg["ph"]["low"]
            issues.append("pH low")
            priority_actions.append("Add lime (chuna) to reduce sourness")
        elif request.ph > ph_max:
            ph_status = "high"
            ph_message = msg["ph"]["high"]
            issues.append("pH high")
            priority_actions.append("Change some water and add cow dung/leaves")
        else:
            ph_status = "optimal"
            ph_message = msg["ph"]["optimal"]
        
        temp_min, temp_max = ranges["temp"]
        if request.temperature < temp_min:
            temp_status = "low"
            temp_message = msg["temp"]["low"]
            issues.append("Temperature low")
            priority_actions.append("Feed less - about half of normal")
        elif request.temperature > temp_max:
            temp_status = "high"
            temp_message = msg["temp"]["high"]
            issues.append("Temperature high")
            priority_actions.append("Turn on air pumps/aerators now")
        else:
            temp_status = "optimal"
            temp_message = msg["temp"]["optimal"]
        
        do_min = ranges["do"][0]
        if request.dissolved_oxygen is not None:
            if request.dissolved_oxygen < 3:
                oxygen_status = "critical"
                oxygen_message = msg["oxygen"]["critical"]
                issues.append("Oxygen critical")
                priority_actions.insert(0, "URGENT: Turn on air pumps immediately!")
            elif request.dissolved_oxygen < do_min:
                oxygen_status = "low"
                oxygen_message = msg["oxygen"]["low"]
                issues.append("Oxygen low")
                priority_actions.append("Start air pumps or change some water")
            else:
                oxygen_status = "optimal"
                oxygen_message = msg["oxygen"]["optimal"]
        else:
            oxygen_status = "not_tested"
            oxygen_message = "Dissolved oxygen not tested"
        
        ammonia_max = ranges["ammonia"][1]
        if request.ammonia > 0.5:
            ammonia_status = "toxic"
            ammonia_message = msg["ammonia"]["toxic"]
            issues.append("Ammonia toxic")
            priority_actions.insert(0, "URGENT: Change half the water immediately!")
        elif request.ammonia > ammonia_max:
            ammonia_status = "elevated"
            ammonia_message = msg["ammonia"]["elevated"]
            issues.append("Ammonia elevated")
            priority_actions.append("Feed less and change some water")
        else:
            ammonia_status = "safe"
            ammonia_message = msg["ammonia"]["safe"]
        
        if len(issues) == 0:
            overall_status = msg["status"]["excellent"]
        elif len(issues) <= 1:
            overall_status = msg["status"]["good"]
        elif len(issues) <= 3:
            overall_status = msg["status"]["warning"]
        else:
            overall_status = msg["status"]["critical"]
        
        recommendations = [
            "Check water daily, especially when weather changes",
            "Don't overfeed - uneaten food pollutes water",
            "Run air pumps more during hot days",
            "Change 10-15% water every week to keep it clean",
            "Write down your water test results to see patterns"
        ]
        
        if request.language == "kn":
            recommendations = [
                "ವಾತಾವರಣ ಬದಲಾದಾಗ ವಿಶೇಷವಾಗಿ ನೀರನ್ನು ಪ್ರತಿದಿನ ಪರಿಶೀಲಿಸಿ",
                "ಅತ್ಯಧಿಕ ತಿನಿಸಬೇಡಿ - ತಿನ್ನದೆ ಬಿಟ್ಟ ಆಹಾರ ನೀರನ್ನು ಮಲಿನಗೊಳಿಸುತ್ತದೆ",
                "ಬಿಸಿ ದಿನಗಳಲ್ಲಿ ಹವೆ ಪಂಪ್ ಹೆಚ್ಚು ಚಲಾಯಿಸಿ",
                "ನೀರನ್ನು ಸ್ವಚ್ಛವಾಗಿಡಲು ಪ್ರತಿ ವಾರ 10-15% ನೀರು ಬದಲಾಯಿಸಿ",
                "ನೀರಿನ ಪರೀಕ್ಷೆ ಫಲಿತಾಂಶಗಳನ್ನು ಬರೆದು ಮಾದರಿಗಳನ್ನು ನೋಡಿ"
            ]
        elif request.language == "hi":
            recommendations = [
                "मौसम बदलने पर विशेष रूप से रोजाना पानी जांचें",
                "ज्यादा न खिलाएं - बचा हुआ खाना पानी को गंदा करता है",
                "गर्म दिनों में हवा के पंप ज्यादा चलाएं",
                "पानी साफ रखने के लिए हर हफ्ते 10-15% पानी बदलें",
                "पानी के टेस्ट के नतीजे लिखें ताकि पैटर्न देख सकें"
            ]

        return WaterQualityResponse(
            overall_status=overall_status,
            ph_analysis={
                "value": request.ph,
                "status": ph_status,
                "message": ph_message,
                "optimal_range": f"{ph_min}-{ph_max}"
            },
            temperature_analysis={
                "value": request.temperature,
                "status": temp_status,
                "message": temp_message,
                "optimal_range": f"{temp_min}-{temp_max}"
            },
            oxygen_analysis={
                "value": request.dissolved_oxygen,
                "status": oxygen_status,
                "message": oxygen_message,
                "optimal_range": f">{do_min} mg/L"
            },
            ammonia_analysis={
                "value": request.ammonia,
                "status": ammonia_status,
                "message": ammonia_message,
                "optimal_range": f"0-{ammonia_max} mg/L"
            },
            recommendations=recommendations,
            priority_actions=priority_actions if priority_actions else ["Continue current maintenance routine"]
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/parameters-guide")
async def get_parameters_guide(language: str = "en"):
    guides = {
        "en": {
            "ph": {"ideal": "6.5-8.5", "dangerous": "<6.0 or >9.0", "test_frequency": "Weekly"},
            "temperature": {"ideal": "20-30°C", "dangerous": "<15 or >35°C", "test_frequency": "Daily"},
            "dissolved_oxygen": {"ideal": ">5 mg/L", "dangerous": "<3 mg/L", "test_frequency": "Daily"},
            "ammonia": {"ideal": "0 mg/L", "dangerous": ">0.5 mg/L", "test_frequency": "Weekly"},
            "nitrite": {"ideal": "0 mg/L", "dangerous": ">0.5 mg/L", "test_frequency": "Monthly"},
            "nitrate": {"ideal": "<50 mg/L", "dangerous": ">100 mg/L", "test_frequency": "Monthly"}
        },
        "kn": {
            "ph": {"ideal": "6.5-8.5", "dangerous": "<6.0 ಅಥವಾ >9.0", "test_frequency": "ವಾರಕ್ಕೊಮ್ಮೆ"},
            "temperature": {"ideal": "20-30°C", "dangerous": "<15 ಅಥವಾ >35°C", "test_frequency": "ದಿನನಿತ್ಯ"},
            "dissolved_oxygen": {"ideal": ">5 mg/L", "dangerous": "<3 mg/L", "test_frequency": "ದಿನನಿತ್ಯ"},
            "ammonia": {"ideal": "0 mg/L", "dangerous": ">0.5 mg/L", "test_frequency": "ವಾರಕ್ಕೊಮ್ಮೆ"},
            "nitrite": {"ideal": "0 mg/L", "dangerous": ">0.5 mg/L", "test_frequency": "ತಿಂಗಳಿಗೊಮ್ಮೆ"},
            "nitrate": {"ideal": "<50 mg/L", "dangerous": ">100 mg/L", "test_frequency": "ತಿಂಗಳಿಗೊಮ್ಮೆ"}
        },
        "hi": {
            "ph": {"ideal": "6.5-8.5", "dangerous": "<6.0 या >9.0", "test_frequency": "साप्ताहिक"},
            "temperature": {"ideal": "20-30°C", "dangerous": "<15 या >35°C", "test_frequency": "दैनिक"},
            "dissolved_oxygen": {"ideal": ">5 mg/L", "dangerous": "<3 mg/L", "test_frequency": "दैनिक"},
            "ammonia": {"ideal": "0 mg/L", "dangerous": ">0.5 mg/L", "test_frequency": "साप्ताहिक"},
            "nitrite": {"ideal": "0 mg/L", "dangerous": ">0.5 mg/L", "test_frequency": "मासिक"},
            "nitrate": {"ideal": "<50 mg/L", "dangerous": ">100 mg/L", "test_frequency": "मासिक"}
        }
    }
    return {"parameters_guide": guides.get(language, guides["en"])}

