from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import Optional, List
import os

from .routers import chatbot, disease, feeding, water_quality, dashboard, alerts, translation

app = FastAPI(
    title="Smart Aquaculture Advisory System",
    description="AI-powered aquaculture management system for farmers",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chatbot.router, prefix="/api/chatbot", tags=["chatbot"])
app.include_router(disease.router, prefix="/api/disease", tags=["disease"])
app.include_router(feeding.router, prefix="/api/feeding", tags=["feeding"])
app.include_router(water_quality.router, prefix="/api/water-quality", tags=["water-quality"])
app.include_router(dashboard.router, prefix="/api/dashboard", tags=["dashboard"])
app.include_router(alerts.router, prefix="/api/alerts", tags=["alerts"])
app.include_router(translation.router, prefix="/api/translation", tags=["translation"])

frontend_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "frontend")

# Serve static files (CSS, JS, Images, Icons)
app.mount("/css", StaticFiles(directory=os.path.join(frontend_path, "css")), name="css")
app.mount("/js", StaticFiles(directory=os.path.join(frontend_path, "js")), name="js")
app.mount("/images", StaticFiles(directory=os.path.join(frontend_path, "images")), name="images")
app.mount("/icons", StaticFiles(directory=os.path.join(frontend_path, "icons")), name="icons")

# Serve root-level static files (sw.js, favicon.ico, manifest.json)
@app.get("/sw.js")
async def serve_sw():
    return FileResponse(os.path.join(frontend_path, "sw.js"))

@app.get("/favicon.ico")
async def serve_favicon():
    favicon_path = os.path.join(frontend_path, "favicon.ico")
    if os.path.exists(favicon_path):
        return FileResponse(favicon_path)
    # Return empty 204 if favicon doesn't exist
    from fastapi.responses import Response
    return Response(status_code=204)

@app.get("/manifest.json")
async def serve_manifest():
    return FileResponse(os.path.join(frontend_path, "manifest.json"))

@app.get("/")
async def read_root():
    return FileResponse(os.path.join(frontend_path, "index.html"))

@app.get("/{page}.html")
async def read_page(page: str):
    file_path = os.path.join(frontend_path, f"{page}.html")
    if os.path.exists(file_path):
        return FileResponse(file_path)
    raise HTTPException(status_code=404, detail="Page not found")

@app.get("/api/health")
async def health_check():
    return {"status": "healthy", "service": "Smart Aquaculture Advisory System"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
