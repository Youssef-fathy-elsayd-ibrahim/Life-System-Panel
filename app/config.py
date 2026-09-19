"""Application configuration for Life System.

This file contains only environment-based settings for the Phase 1 skeleton.
"""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://life_system:life_system_password@localhost:5432/life_system",
)
APP_ENV = os.getenv("APP_ENV", "development")
STREAMLIT_PORT = int(os.getenv("STREAMLIT_PORT", "8501"))
APP_USER_NAME = os.getenv("APP_USER_NAME", "Youssef")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
AI_PROVIDER = os.getenv("AI_PROVIDER", "gemini")
CAREER_PATH = [
    "Data Analyst",
    "Data Engineer",
    "Data Scientist",
    "Data Scientist Specialist",
    "Senior Data Scientist Specialist",
]
LIFE_AREAS = [
    "Career",
    "Learning",
    "Fitness",
    "Personal Development",
    "Spiritual",
    "Health",
]
