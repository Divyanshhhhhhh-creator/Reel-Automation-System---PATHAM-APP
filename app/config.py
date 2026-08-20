"""
Central configuration for the UPSC Flashcards Reel Automation System.
All paths, colors, fonts, and video settings are defined here.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# ─── Paatham API Configuration ─────────────────────────────────────────────
PAATHAM_API_BASE_URL = os.getenv("PAATHAM_API_BASE_URL", "https://paatham.com/flashcards/api")
PAATHAM_API_EMAIL = os.getenv("PAATHAM_API_EMAIL", "demo@paatham.com")
PAATHAM_API_PASSWORD = os.getenv("PAATHAM_API_PASSWORD", "demo123")

# ─── Base Paths ───────────────────────────────────────────────────────────
BASE_DIR = Path(__file__).resolve().parent.parent
APP_DIR = BASE_DIR / "app"
ASSETS_DIR = APP_DIR / "assets"
OUTPUT_DIR = BASE_DIR / "output"
TEMP_DIR = BASE_DIR / "temp"

# Create directories on import
OUTPUT_DIR.mkdir(exist_ok=True)
TEMP_DIR.mkdir(exist_ok=True)
ASSETS_DIR.mkdir(exist_ok=True)

# ─── Video Settings ───────────────────────────────────────────────────────
VIDEO_WIDTH = 1080
VIDEO_HEIGHT = 1920
VIDEO_FPS = 30
VIDEO_CODEC = "libx264"

# Slide durations (seconds)
QUESTION_DURATION = 5
ANSWER_DURATION = 4
CTA_DURATION = 3

# ─── Font Settings ────────────────────────────────────────────────────────
FONT_DIR = Path("C:/Windows/Fonts")

# Try multiple font options in priority order
_FONT_CANDIDATES_BOLD = ["segoeuib.ttf", "arialbd.ttf", "calibrib.ttf"]
_FONT_CANDIDATES_REGULAR = ["segoeui.ttf", "arial.ttf", "calibri.ttf"]
_FONT_CANDIDATES_LIGHT = ["segoeuil.ttf", "segoeui.ttf", "arial.ttf"]

def _find_font(candidates):
    """Find the first available font from the candidates list."""
    for font_name in candidates:
        path = FONT_DIR / font_name
        if path.exists():
            return str(path)
    # Last resort fallback
    return str(FONT_DIR / "arial.ttf")

FONT_BOLD = _find_font(_FONT_CANDIDATES_BOLD)
FONT_REGULAR = _find_font(_FONT_CANDIDATES_REGULAR)
FONT_LIGHT = _find_font(_FONT_CANDIDATES_LIGHT)

# ─── Color Palette ────────────────────────────────────────────────────────
# Matched to the "Flashcards by Patham" app theme:
#   - Clean white/cream backgrounds
#   - Navy blue header bar
#   - Amber/Gold CTA buttons
#   - Green success cards, Red error cards
#   - Teal accents from the logo
COLORS = {
    # ── App brand colors ──
    "navy":         (26, 35, 126),      # #1A237E — header bar
    "navy_dark":    (20, 28, 100),      # Darker variant
    "amber":        (249, 168, 37),     # #F9A825 — CTA buttons
    "amber_light":  (255, 193, 7),      # #FFC107 — button hover/glow
    "teal":         (0, 150, 136),      # #009688 — logo accent
    "teal_light":   (77, 182, 172),     # #4DB6AC — lighter teal
    "green_ok":     (46, 125, 50),      # #2E7D32 — correct answer BG
    "green_light":  (200, 230, 201),    # #C8E6C9 — correct option tint
    "red_err":      (229, 57, 53),      # #E53935 — wrong answer BG
    "red_light":    (255, 205, 210),    # #FFCDD2 — wrong option tint

    # ── Question frame ──
    "q_bg":         (255, 255, 255),    # Clean white
    "q_bg_cream":   (255, 248, 232),    # Warm cream (blob areas)
    "q_card":       (245, 245, 245),    # #F5F5F5 — question card
    "q_card_border":(224, 224, 224),    # #E0E0E0 — card border

    # ── Answer frame ──
    "a_bg":         (255, 255, 255),    # Clean white
    "a_card_green": (46, 125, 50),      # Green explanation card
    "a_card_green_lt": (232, 245, 233), # Light green tint

    # ── CTA frame ──
    "cta_bg":       (255, 255, 255),    # Clean white
    "cta_bg_cream": (255, 248, 225),    # Warm cream

    # ── Text ──
    "white":        (255, 255, 255),
    "off_white":    (250, 250, 250),
    "black":        (33, 33, 33),       # #212121 — primary text
    "dark_gray":    (66, 66, 66),       # #424242 — secondary text
    "medium_gray":  (117, 117, 117),    # #757575 — hint text
    "light_gray":   (189, 189, 189),    # #BDBDBD — borders
    "gold":         (249, 168, 37),     # Same as amber
    "dark_text":    (33, 33, 33),
}

# ─── Database ─────────────────────────────────────────────────────────────
DATABASE_URL = f"sqlite:///{BASE_DIR / 'flashcards.db'}"

# ─── Audio ────────────────────────────────────────────────────────────────
BACKGROUND_AUDIO_PATH = ASSETS_DIR / "background_music.mp3"

# ─── Social Media & Scheduling ────────────────────────────────────────────
APP_NAME = "Flashcards by Patham"
APP_TAGLINE = "Master Your Exams"
CTA_TEXT = "Download Now!"
INSTAGRAM_HANDLE = "@flashcards_by_patham"

POST_TIME = os.getenv("POST_TIME", "09:00")  # Default post time for scheduler
IG_USERNAME = os.getenv("IG_USERNAME", "")
IG_PASSWORD = os.getenv("IG_PASSWORD", "")

# Hashtags mapped by subject
HASHTAGS = {
    "History": "#upschistory #modernhistory #ancientindia",
    "Geography": "#upscgeography #indianmap #worldgeography",
    "Indian Polity": "#upscpolity #indianconstitution #laxmikanth",
    "Economics": "#upsceconomics #indianeconomy",
    "Environment": "#upscenvironment #ecology",
    "Science & Technology": "#upscscience #techcurrentaffairs",
    "Art & Culture": "#upscartandculture #indianheritage",
    "default": "#upscprelims #upscpreparation"
}
BASE_HASHTAGS = "#upsc #ias #ips #upscmotivation #dailyquiz #civilservices"
