# 🐟 Smart Aquaculture Advisory System

An AI-powered web application that acts as a 24/7 digital expert assistant for fish and shrimp farmers. The system provides real-time guidance on disease detection, feeding optimization, water quality management, and more - all in multiple languages (English, Kannada, Hindi).

## ✨ Features

### 1. 🤖 AI Chatbot
- Get instant answers to aquaculture questions
- Multilingual support (English, Kannada, Hindi)
- Natural language understanding for farming queries

### 2. 🦠 Disease Detection & Diagnosis
- Symptom-based disease identification
- Treatment recommendations
- Prevention strategies
- Urgency classification (High/Medium/Low)

### 3. 🍽️ Smart Feeding Planner
- Calculate optimal feeding schedules
- Determine daily feed quantities based on:
  - Fish type and age
  - Pond size
  - Water temperature
  - Fish count

### 4. 💧 Water Quality Analysis
- Monitor pH, temperature, dissolved oxygen, ammonia
- Get real-time analysis and recommendations
- Priority action alerts
- Water parameter guidelines

### 5. 📊 Farm Dashboard
- Overview of all ponds
- Total fish count tracking
- Active alerts and notifications
- Recent activity log
- Weather summary

### 6. 🚨 Smart Alerts
- Critical condition notifications
- Feeding reminders
- Water quality warnings
- Disease risk alerts

### 7. 🌍 Multilingual Support
Full support for:
- English
- Kannada (ಕನ್ನಡ)
- Hindi (हिंदी)

## 🏗️ Architecture

### Backend (FastAPI)
```
backend/
├── app/
│   ├── main.py              # FastAPI application entry
│   ├── routers/
│   │   ├── chatbot.py       # AI chatbot endpoints
│   │   ├── disease.py       # Disease diagnosis
│   │   ├── feeding.py       # Feeding calculations
│   │   ├── water_quality.py # Water analysis
│   │   ├── dashboard.py     # Dashboard data
│   │   └── alerts.py        # Alert system
│   └── __init__.py
```

### Frontend (HTML/CSS/JS)
```
frontend/
├── index.html          # Home page
├── chatbot.html        # AI chatbot interface
├── disease.html        # Disease diagnosis
├── feeding.html        # Feeding planner
├── water.html          # Water quality analysis
├── dashboard.html      # Farm dashboard
├── css/
│   └── style.css      # Styles
└── js/
    └── main.js        # Common JavaScript utilities
```

## 🚀 Getting Started

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)

### Installation

1. **Clone or extract the project** to your desired location

2. **Navigate to the project directory**:
   ```bash
   cd aquaculture-advisory-system
   ```

3. **Run the launcher script** (automatically installs dependencies):
   ```bash
   python start.py
   ```

   Or manually:
   ```bash
   pip install -r requirements.txt
   python -m uvicorn backend.app.main:app --host 0.0.0.0 --port 8000 --reload
   ```

4. **Access the application**:
   - Open your browser and go to: http://localhost:8000
   - API documentation: http://localhost:8000/docs

## 📱 Usage

### For Farmers:
1. **Home Page** - Overview of all features
2. **AI Advisor** - Ask questions like "Why are my fish dying?"
3. **Disease Check** - Select symptoms to get diagnosis
4. **Feeding Planner** - Enter pond details for feeding recommendations
5. **Water Quality** - Input water parameters for analysis
6. **Dashboard** - Monitor your entire farm

### API Endpoints:
- `POST /api/chatbot/message` - Chat with AI advisor
- `POST /api/disease/diagnose` - Get disease diagnosis
- `POST /api/feeding/recommend` - Get feeding recommendations
- `POST /api/water-quality/analyze` - Analyze water quality
- `GET /api/dashboard/summary/{farmer_id}` - Get dashboard data

## 🛠️ Tech Stack

- **Backend**: Python, FastAPI
- **Frontend**: HTML5, CSS3, JavaScript
- **API**: RESTful API with automatic documentation
- **No Database Required**: Uses in-memory storage for demo (can be extended)

## 🌐 Browser Compatibility

- Chrome/Edge 90+
- Firefox 88+
- Safari 14+
- Mobile browsers (iOS Safari, Chrome Mobile)

## 🔧 Development

### Project Structure
```
aquaculture-advisory-system/
├── backend/              # FastAPI backend
├── frontend/             # HTML/CSS/JS frontend
├── requirements.txt      # Python dependencies
├── start.py             # Launcher script
└── README.md            # This file
```

### Adding New Features
1. Add API endpoints in `backend/app/routers/`
2. Create corresponding HTML page in `frontend/`
3. Update navigation in all HTML files
4. Add translations for multilingual support

## 📝 License

This project is open source and available under the MIT License.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit issues or pull requests.

## 📞 Support

For support or questions, please open an issue on the project repository.

---

**Empowering farmers with AI-powered aquaculture management** 🌊🐟
