from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional

router = APIRouter()

class FeedingRequest(BaseModel):
    fish_type: str
    fish_age_months: int
    pond_size_sqm: float
    fish_count: int
    average_fish_weight_grams: Optional[float] = None
    water_temperature: Optional[float] = None
    language: str = "en"

class FeedingResponse(BaseModel):
    daily_feed_amount_kg: float
    feedings_per_day: int
    feeding_times: list
    feed_type: str
    special_instructions: str
    weekly_schedule: dict
    dietary_preference: str
    feeding_behavior: str
    current_growth_stage: str
    recommended_protein: int
    supplements: str
    special_notes: str

FEEDING_GUIDELINES = {
    "Catfish": {
        "feed_rate": 0.03,
        "min_temp": 20,
        "best_temp": 28,
        "food_strength": "Strong food (32-36% protein)",
        "dietary_preference": "Eats both plant and animal food",
        "feeding_behavior": "Feeds at bottom, active at night",
        "growth_stages": {
            "fry": {"months_range": "0-3", "feed_rate": 0.05, "protein": 40},
            "fingerling": {"months_range": "3-6", "feed_rate": 0.04, "protein": 35},
            "grow_out": {"months_range": "6-12", "feed_rate": 0.03, "protein": 32},
            "adult": {"months_range": "12+", "feed_rate": 0.025, "protein": 28}
        },
        "supplements": "Add vitamin C and E for health",
        "special_notes": "Can survive in low oxygen. Feed in evening for best results."
    },
    "Tilapia": {
        "feed_rate": 0.025,
        "min_temp": 22,
        "best_temp": 28,
        "food_strength": "Normal food (28-32% protein)",
        "dietary_preference": "Likes plant-based food",
        "feeding_behavior": "Feeds at surface and middle, active during day",
        "growth_stages": {
            "fry": {"months_range": "0-2", "feed_rate": 0.06, "protein": 35},
            "fingerling": {"months_range": "2-4", "feed_rate": 0.04, "protein": 30},
            "grow_out": {"months_range": "4-8", "feed_rate": 0.025, "protein": 28},
            "adult": {"months_range": "8+", "feed_rate": 0.02, "protein": 25}
        },
        "supplements": "Add algae or vegetable matter",
        "special_notes": "Very strong fish. Can survive in poor water. Add vegetables to diet."
    },
    "Rohu": {
        "feed_rate": 0.025,
        "min_temp": 18,
        "best_temp": 28,
        "food_strength": "Normal food (25-30% protein)",
        "dietary_preference": "Eats plant food, feeds at surface",
        "feeding_behavior": "Feeds at surface and middle, likes plants",
        "growth_stages": {
            "fry": {"months_range": "0-3", "feed_rate": 0.05, "protein": 35},
            "fingerling": {"months_range": "3-6", "feed_rate": 0.035, "protein": 30},
            "grow_out": {"months_range": "6-10", "feed_rate": 0.025, "protein": 28},
            "adult": {"months_range": "10+", "feed_rate": 0.02, "protein": 25}
        },
        "supplements": "Rice bran, mustard oil cake, soybean meal",
        "special_notes": "Indian carp. Good for mixed farming with other fish."
    },
    "Mrigal": {
        "feed_rate": 0.025,
        "min_temp": 18,
        "best_temp": 28,
        "food_strength": "Normal food (25-30% protein)",
        "dietary_preference": "Eats from pond bottom",
        "feeding_behavior": "Feeds at bottom, cleans pond",
        "growth_stages": {
            "fry": {"months_range": "0-3", "feed_rate": 0.05, "protein": 35},
            "fingerling": {"months_range": "3-6", "feed_rate": 0.035, "protein": 30},
            "grow_out": {"months_range": "6-10", "feed_rate": 0.025, "protein": 28},
            "adult": {"months_range": "10+", "feed_rate": 0.02, "protein": 25}
        },
        "supplements": "Organic manure helps",
        "special_notes": "Indian carp. Excellent for keeping pond clean. Best with other fish."
    },
    "Grass Carp": {
        "feed_rate": 0.02,
        "min_temp": 20,
        "best_temp": 25,
        "food_strength": "Light food with greens (20-25% protein)",
        "dietary_preference": "Eats plants and grass",
        "feeding_behavior": "Grazes on plants, needs vegetation",
        "growth_stages": {
            "fry": {"months_range": "0-2", "feed_rate": 0.04, "protein": 30},
            "fingerling": {"months_range": "2-5", "feed_rate": 0.03, "protein": 25},
            "grow_out": {"months_range": "5-12", "feed_rate": 0.02, "protein": 22},
            "adult": {"months_range": "12+", "feed_rate": 0.015, "protein": 20}
        },
        "supplements": "Fresh grass, duckweed, aquatic plants",
        "special_notes": "Needs plants in pond. Good for controlling weeds. Feed grass."
    },
    "Common Carp": {
        "feed_rate": 0.025,
        "min_temp": 18,
        "best_temp": 26,
        "food_strength": "Normal strong food (28-32% protein)",
        "dietary_preference": "Eats almost anything",
        "feeding_behavior": "Feeds at bottom, very adaptable",
        "growth_stages": {
            "fry": {"months_range": "0-3", "feed_rate": 0.05, "protein": 38},
            "fingerling": {"months_range": "3-6", "feed_rate": 0.04, "protein": 32},
            "grow_out": {"months_range": "6-12", "feed_rate": 0.025, "protein": 28},
            "adult": {"months_range": "12+", "feed_rate": 0.02, "protein": 25}
        },
        "supplements": "Wheat bran, rice bran, earthworms",
        "special_notes": "Very strong and grows fast. Don't let them overpopulate."
    },
    "Silver Carp": {
        "feed_rate": 0.02,
        "min_temp": 18,
        "best_temp": 26,
        "food_strength": "Light food (20-25% protein)",
        "dietary_preference": "Eats small organisms in water",
        "feeding_behavior": "Filters water for food",
        "growth_stages": {
            "fry": {"months_range": "0-2", "feed_rate": 0.04, "protein": 30},
            "fingerling": {"months_range": "2-5", "feed_rate": 0.025, "protein": 25},
            "grow_out": {"months_range": "5-10", "feed_rate": 0.02, "protein": 22},
            "adult": {"months_range": "10+", "feed_rate": 0.015, "protein": 20}
        },
        "supplements": "Use organic fertilizer to grow natural food",
        "special_notes": "Filter feeder. Needs good natural food growth. Best with other fish."
    },
    "Pangasius": {
        "feed_rate": 0.035,
        "min_temp": 24,
        "best_temp": 30,
        "food_strength": "Strong food (26-30% protein)",
        "dietary_preference": "Likes protein-rich food",
        "feeding_behavior": "Aggressive eater, feeds at surface and middle",
        "growth_stages": {
            "fry": {"months_range": "0-2", "feed_rate": 0.08, "protein": 40},
            "fingerling": {"months_range": "2-4", "feed_rate": 0.05, "protein": 35},
            "grow_out": {"months_range": "4-8", "feed_rate": 0.035, "protein": 30},
            "adult": {"months_range": "8+", "feed_rate": 0.025, "protein": 26}
        },
        "supplements": "Fish meal, soybean meal, vitamins",
        "special_notes": "Fast-growing catfish. Needs high protein. Sensitive to cold water."
    },
    "Trout": {
        "feed_rate": 0.015,
        "min_temp": 10,
        "best_temp": 15,
        "food_strength": "Very strong food (40-45% protein)",
        "dietary_preference": "Needs high protein food",
        "feeding_behavior": "Feeds at surface, needs cold clean water",
        "growth_stages": {
            "fry": {"months_range": "0-2", "feed_rate": 0.04, "protein": 50},
            "fingerling": {"months_range": "2-4", "feed_rate": 0.03, "protein": 45},
            "grow_out": {"months_range": "4-8", "feed_rate": 0.02, "protein": 42},
            "adult": {"months_range": "8+", "feed_rate": 0.015, "protein": 40}
        },
        "supplements": "Fish oil, fish meal, high-quality protein",
        "special_notes": "Cold water fish. Needs clean water with lots of oxygen. Very sensitive."
    }
}

MESSAGES = {
    "en": {
        "feed_types": {
            "high_protein": "Strong growth food (for growing fish)",
            "standard": "Normal fish food from shop",
            "low_protein": "Light food (for big fish)"
        },
        "instructions": {
            "optimal": "Feed at same times daily. Watch if fish eat well. Change amount if needed.",
            "cold": "Water is cold. Feed half of normal amount. Watch fish activity.",
            "hot": "Water is hot. Run air pumps more. Feed when water is cooler (morning/evening).",
            "young": "Small fish need food 3 times a day in small amounts to grow well.",
            "adult": "Big fish need food 2 times a day. Just enough to keep them healthy."
        },
        "feeding_times": ["8:00 AM", "12:00 PM", "4:00 PM"]
    },
    "kn": {
        "feed_types": {
            "high_protein": "ಬಲವಾದ ಬೆಳವಣಿಗೆ ಆಹಾರ (ಮೀನಿನ ಅಂಗಡಿಯಿಂದ ಖರೀದಿಸಿ - ಬೆಳೆಯುತ್ತಿರುವ ಮೀನುಗಳಿಗೆ)",
            "standard": "ಸಾಮಾನ್ಯ ಮೀನಿನ ಆಹಾರ ಅಂಗಡಿಯಿಂದ",
            "low_protein": "ಹल्कಾ ಆಹಾರ (ಬೆಳವಣಿಗೆ ನಿಲ್ಲಿಸಿದ ದೊಡ್ಡ ಮೀನುಗಳಿಗೆ)"
        },
        "instructions": {
            "optimal": "ಪ್ರತಿದಿನ ಒಂದೇ ಸಮಯದಲ್ಲಿ ತಿನಿಸಿ. ಮೀನು ಚೆನ್ನಾಗಿ ತಿನ್ನುತ್ತದೆಯೇ ಎಂದು ನೋಡಿ. ಅಗತ್ಯವಿದ್ದರೆ ಪ್ರಮಾಣವನ್ನು ಬದಲಾಯಿಸಿ.",
            "cold": "ನೀರು ತಂಪಾಗಿದೆ. ಸಾಮಾನ್ಯದ ಅರ್ಧ ಆಹಾರ ನೀಡಿ. ಮೀನಿನ ಚಟುವಟಿಕೆಯನ್ನು ಗಮನಿಸಿ.",
            "hot": "ನೀರು ಬಿಸಿಯಾಗಿದೆ. ಹವೆ ಪಂಪ್ ಹೆಚ್ಚು ಚಲಾಯಿಸಿ. ನೀರು ತಂಪಾಗಿರುವಾಗ (ಬೆಳಿಗ್ಗೆ/ಸಂಜೆ) ತಿನಿಸಿ.",
            "young": "ಚಿಕ್ಕ ಮೀನುಗಳಿಗೆ ದಿನಕ್ಕೆ 3 ಬಾರಿ ಕಡಿಮೆ ಪ್ರಮಾಣದಲ್ಲಿ ಆಹಾರ ಬೇಕು ಚೆನ್ನಾಗಿ ಬೆಳೆಯಲು.",
            "adult": "ದೊಡ್ಡ ಮೀನುಗಳಿಗೆ ದಿನಕ್ಕೆ 2 ಬಾರಿ ಆಹಾರ ಬೇಕು. ಆರೋಗ್ಯವಾಗಿಡಲು ಸಾಕಷ್ಟು ಮಾತ್ರ."
        },
        "feeding_times": ["ಬೆಳಿಗ್ಗೆ 8:00", "ಮಧ್ಯಾಹ್ನ 12:00", "ಸಂಜೆ 4:00"]
    },
    "hi": {
        "feed_types": {
            "high_protein": "मजबूत बढ़ने वाला खाना (मछली की दुकान से खरीदें - बढ़ती मछली के लिए)",
            "standard": "सामान्य मछली का खाना दुकान से",
            "low_protein": "हल्का खाना (बड़ी मछली के लिए जो बढ़ना बंद कर दी है)"
        },
        "instructions": {
            "optimal": "रोज एक ही समय पर खाना दें। देखें मछली अच्छे से खा रही है। जरूरत हो तो मात्रा बदलें।",
            "cold": "पानी ठंडा है। आधा खाना दें। मछली की हरकत देखें।",
            "hot": "पानी गर्म है। हवा के पंप ज्यादा चलाएं। जब पानी ठंडा हो (सुबह/शाम) तब खिलाएं।",
            "young": "छोटी मछली को दिन में 3 बार थोड़ा-थोड़ा खाना चाहिए अच्छे से बढ़ने के लिए।",
            "adult": "बड़ी मछली को दिन में 2 बार खाना चाहिए। सेहत के लिए बस इतना ही काफी।"
        },
        "feeding_times": ["सुबह 8:00", "दोपहर 12:00", "शाम 4:00"]
    }
}

@router.post("/recommend", response_model=FeedingResponse)
async def get_feeding_recommendation(request: FeedingRequest):
    try:
        fish_info = FEEDING_GUIDELINES.get(request.fish_type, FEEDING_GUIDELINES["Catfish"])
        msg = MESSAGES.get(request.language, MESSAGES["en"])
        
        # Handle missing fish_age_months - default to 6 months (fingerling/grow-out stage)
        fish_age = request.fish_age_months if request.fish_age_months is not None else 6
        
        if request.average_fish_weight_grams:
            total_biomass_kg = (request.fish_count * request.average_fish_weight_grams) / 1000
        else:
            estimated_weight = 100 if fish_age < 3 else 250 if fish_age < 6 else 500
            total_biomass_kg = (request.fish_count * estimated_weight) / 1000
        
        base_feed_rate = fish_info["feed_rate"]
        
        if request.water_temperature:
            if request.water_temperature < fish_info["min_temp"]:
                feed_rate = base_feed_rate * 0.5
            elif request.water_temperature > 32:
                feed_rate = base_feed_rate * 0.7
            else:
                feed_rate = base_feed_rate
        else:
            feed_rate = base_feed_rate
        
        daily_feed_amount = total_biomass_kg * feed_rate
        
        # Determine growth stage and protein requirement
        growth_stages = fish_info["growth_stages"]
        if fish_age < 3:
            current_stage = "fry"
            feedings_per_day = 3
            feed_type = msg["feed_types"]["high_protein"]
            special_instruction = msg["instructions"]["young"]
        elif fish_age < 6:
            current_stage = "fingerling"
            feedings_per_day = 2
            feed_type = msg["feed_types"]["high_protein"]
            special_instruction = msg["instructions"]["optimal"]
        elif fish_age < 12:
            current_stage = "grow_out"
            feedings_per_day = 2
            feed_type = msg["feed_types"]["high_protein"]
            special_instruction = msg["instructions"]["optimal"]
        else:
            current_stage = "adult"
            feedings_per_day = 2
            feed_type = msg["feed_types"]["standard"]
            special_instruction = msg["instructions"]["adult"]
        
        stage_info = growth_stages.get(current_stage, growth_stages["adult"])
        recommended_protein = stage_info["protein"]
        
        if request.water_temperature:
            if request.water_temperature < fish_info["min_temp"]:
                special_instruction = msg["instructions"]["cold"]
            elif request.water_temperature > 32:
                special_instruction = msg["instructions"]["hot"]
        
        feeding_times = msg["feeding_times"][:feedings_per_day]
        
        per_feeding_amount = daily_feed_amount / feedings_per_day
        
        weekly_schedule = {
            "monday": f"{per_feeding_amount:.2f} kg x {feedings_per_day} times",
            "tuesday": f"{per_feeding_amount:.2f} kg x {feedings_per_day} times",
            "wednesday": f"{per_feeding_amount:.2f} kg x {feedings_per_day} times",
            "thursday": f"{per_feeding_amount:.2f} kg x {feedings_per_day} times",
            "friday": f"{per_feeding_amount:.2f} kg x {feedings_per_day} times",
            "saturday": f"{per_feeding_amount:.2f} kg x {feedings_per_day} times",
            "sunday": f"{per_feeding_amount:.2f} kg x {feedings_per_day} times (or reduce by 10% for rest day)"
        }
        
        return FeedingResponse(
            daily_feed_amount_kg=round(daily_feed_amount, 2),
            feedings_per_day=feedings_per_day,
            feeding_times=feeding_times,
            feed_type=feed_type,
            special_instructions=special_instruction,
            weekly_schedule=weekly_schedule,
            dietary_preference=fish_info["dietary_preference"],
            feeding_behavior=fish_info["feeding_behavior"],
            current_growth_stage=f"{current_stage} ({stage_info['months_range']} months)",
            recommended_protein=recommended_protein,
            supplements=fish_info["supplements"],
            special_notes=fish_info["special_notes"]
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/fish-types")
async def get_fish_types():
    return {"fish_types": list(FEEDING_GUIDELINES.keys())}
