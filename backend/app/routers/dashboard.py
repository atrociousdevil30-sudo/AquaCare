from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime, timedelta
import httpx

router = APIRouter()

async def geocode_city(city: str):
    """
    Convert city name to latitude/longitude using Open-Meteo geocoding API (free, no API key)
    """
    try:
        print(f"[Weather API] Geocoding city: {city}")
        url = f"https://geocoding-api.open-meteo.com/v1/search?name={city}&count=1&language=en&format=json"
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(url)
            response.raise_for_status()
            data = response.json()
            
            results = data.get("results", [])
            if results and len(results) > 0:
                location = {
                    "latitude": results[0].get("latitude"),
                    "longitude": results[0].get("longitude"),
                    "name": results[0].get("name"),
                    "country": results[0].get("country")
                }
                print(f"[Weather API] Geocoded {city} to: {location}")
                return location
            print(f"[Weather API] No results found for city: {city}")
            return None
    except Exception as e:
        print(f"[Weather API] Geocoding error: {e}")
        return None

async def fetch_weather(latitude: float = 20.5937, longitude: float = 78.9629, city: str = None):
    """
    Fetch real weather data from Open-Meteo API (free, no API key required)
    Default location: Hyderabad, India
    If city is provided, geocode it first to get coordinates
    """
    try:
        # If city is provided, geocode it to get coordinates
        if city:
            location = await geocode_city(city)
            if location:
                latitude = location["latitude"]
                longitude = location["longitude"]
            else:
                print(f"[Weather API] Could not geocode city: {city}, using default location")
        
        print(f"[Weather API] Fetching weather for lat={latitude}, lon={longitude}")
        url = f"https://api.open-meteo.com/v1/forecast?latitude={latitude}&longitude={longitude}&current_weather=true"
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(url)
            response.raise_for_status()
            data = response.json()
            
            current = data.get("current_weather", {})
            temp = current.get("temperature", 25)
            weather_code = current.get("weathercode", 0)
            
            # Map weather codes to conditions
            weather_conditions = {
                0: "Clear sky",
                1: "Mainly clear",
                2: "Partly cloudy",
                3: "Overcast",
                45: "Fog",
                48: "Depositing rime fog",
                51: "Light drizzle",
                53: "Moderate drizzle",
                55: "Dense drizzle",
                61: "Slight rain",
                63: "Moderate rain",
                65: "Heavy rain",
                71: "Slight snow",
                73: "Moderate snow",
                75: "Heavy snow",
                95: "Thunderstorm",
                96: "Thunderstorm with hail",
                99: "Thunderstorm with heavy hail"
            }
            
            condition = weather_conditions.get(weather_code, "Unknown")
            
            weather_result = {
                "temperature": f"{temp}°C",
                "condition": condition,
                "humidity": "N/A",  # Open-Meteo free tier doesn't include humidity
                "forecast": "Check weather service",
                "alert": "No alerts available",
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "source": "Open-Meteo API (Real-time)"
            }
            print(f"[Weather API] Weather fetched successfully: {weather_result}")
            return weather_result
    except Exception as e:
        # Fallback to default weather if API fails
        print(f"[Weather API] Error fetching weather: {e}, using fallback")
        return {
            "temperature": "25°C",
            "condition": "Unable to fetch (API Error)",
            "humidity": "N/A",
            "forecast": "Check weather service",
            "alert": f"Weather API error: {str(e)}",
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "source": "Fallback (API Failed)"
        }

class DashboardData(BaseModel):
    farmer_id: str
    farm_name: str
    total_ponds: int
    total_fish_count: int
    alerts_summary: dict
    recent_activities: List[dict]
    water_quality_status: dict
    feeding_summary: dict
    weather_summary: dict

class AlertHistory(BaseModel):
    alert_id: str
    type: str
    severity: str
    message: str
    timestamp: str
    resolved: bool

DEMO_DATA = {
    "ponds": [
        {"id": "pond_1", "name": "Pond A - Main", "size_sqm": 500, "fish_count": 2500, "fish_type": "Catfish", "status": "healthy"},
        {"id": "pond_2", "name": "Pond B - Secondary", "size_sqm": 300, "fish_count": 1500, "fish_type": "Tilapia", "status": "warning"},
        {"id": "pond_3", "name": "Pond C - Nursery", "size_sqm": 100, "fish_count": 5000, "fish_type": "Mixed", "status": "healthy"}
    ],
    "recent_activities": [
        {"action": "Water quality test", "pond": "Pond A", "timestamp": "2024-01-15 08:30", "result": "All parameters normal"},
        {"action": "Feeding", "pond": "Pond B", "timestamp": "2024-01-15 08:00", "amount": "12.5 kg", "result": "Normal consumption"},
        {"action": "Disease check", "pond": "Pond C", "timestamp": "2024-01-14 16:00", "result": "No issues found"},
        {"action": "Water exchange", "pond": "Pond A", "timestamp": "2024-01-14 09:00", "amount": "15%", "result": "Completed"}
    ],
    "alerts": [
        {"alert_id": "alt_001", "type": "water_quality", "severity": "warning", "message": "Pond B pH slightly elevated (8.8)", "timestamp": "2024-01-15 07:00", "resolved": False},
        {"alert_id": "alt_002", "type": "feeding", "severity": "info", "message": "Feeding reminder for Pond C", "timestamp": "2024-01-15 07:30", "resolved": True},
        {"alert_id": "alt_003", "type": "disease", "severity": "high", "message": "Temperature drop alert - All ponds", "timestamp": "2024-01-14 20:00", "resolved": True}
    ]
}

@router.get("/summary/{farmer_id}")
async def get_dashboard_summary(farmer_id: str, language: str = "en", city: str = None):
    try:
        print(f"[Dashboard] Request received - farmer_id: {farmer_id}, language: {language}, city: {city}")
        ponds = DEMO_DATA["ponds"]
        total_fish = sum(p["fish_count"] for p in ponds)
        
        alerts_summary = {
            "total": len(DEMO_DATA["alerts"]),
            "critical": len([a for a in DEMO_DATA["alerts"] if a["severity"] == "critical" and not a["resolved"]]),
            "warning": len([a for a in DEMO_DATA["alerts"] if a["severity"] == "warning" and not a["resolved"]]),
            "info": len([a for a in DEMO_DATA["alerts"] if a["severity"] == "info" and not a["resolved"]])
        }
        
        pond_status = {
            "healthy": len([p for p in ponds if p["status"] == "healthy"]),
            "warning": len([p for p in ponds if p["status"] == "warning"]),
            "critical": len([p for p in ponds if p["status"] == "critical"])
        }
        
        water_quality = {
            "overall_status": "Good" if pond_status["warning"] == 0 and pond_status["critical"] == 0 else "Needs Attention",
            "last_test": "2024-01-15 08:30",
            "parameters_within_range": "5/5",
            "ponds_tested": f"{len(ponds)}/{len(ponds)}"
        }
        
        feeding = {
            "today_feed_used_kg": 45.5,
            "planned_feed_kg": 48.0,
            "feeding_efficiency": "95%",
            "next_feeding": "2024-01-15 16:00"
        }
        
        # Fetch real weather from Open-Meteo API
        weather = await fetch_weather(city=city)
        
        if language == "kn":
            water_quality["overall_status"] = "ಒಳ್ಳೆಯದು" if pond_status["warning"] == 0 else "ಗಮನ ಬೇಕು"
        elif language == "hi":
            water_quality["overall_status"] = "अच्छा" if pond_status["warning"] == 0 else "ध्यान दें"
        
        return {
            "farmer_id": farmer_id,
            "farm_name": "Green Valley Aquafarm",
            "total_ponds": len(ponds),
            "total_fish_count": total_fish,
            "ponds": ponds,
            "alerts_summary": alerts_summary,
            "pond_status": pond_status,
            "recent_activities": DEMO_DATA["recent_activities"],
            "water_quality_status": water_quality,
            "feeding_summary": feeding,
            "weather_summary": weather
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/alerts/{farmer_id}")
async def get_alert_history(farmer_id: str, resolved: bool = None):
    try:
        alerts = DEMO_DATA["alerts"]
        if resolved is not None:
            alerts = [a for a in alerts if a["resolved"] == resolved]
        return {"alerts": alerts}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/ponds/{farmer_id}")
async def get_pond_details(farmer_id: str):
    try:
        return {"ponds": DEMO_DATA["ponds"]}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/pond/add")
async def add_pond(pond_data: dict):
    try:
        new_pond = {
            "id": f"pond_{len(DEMO_DATA['ponds']) + 1}",
            "name": pond_data.get("name"),
            "size_sqm": pond_data.get("size_sqm"),
            "fish_count": pond_data.get("fish_count"),
            "fish_type": pond_data.get("fish_type"),
            "status": "healthy"
        }
        DEMO_DATA["ponds"].append(new_pond)
        return {"success": True, "pond": new_pond}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
