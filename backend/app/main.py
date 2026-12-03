
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import (
    auth,
    cases,
    invitations,
    evidence,
    analysis
)


app = FastAPI(
    title="Family Shield API",
    description="AI Scam Response & Family Coordination",
    version="1.0.0"
)


# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://family-shield-fawn.vercel.app",
        "https://family-shield-demofamily-shield-dem.vercel.app",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:5500",
        "http://127.0.0.1:5500"
    ],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"]
)


# API routers
app.include_router(auth.router)
app.include_router(cases.router)
app.include_router(invitations.router)
app.include_router(evidence.router)
app.include_router(analysis.router)


@app.get("/")
def root():
    return {
        "message": "Family Shield Backend is running"
    }


@app.api_route("/api/health", methods=["GET", "HEAD"])
def health_check():
    return {
        "status": "ok",
        "service": "family-shield-backend"
    }

from app.routers import ai_demo
app.include_router(ai_demo.router)

