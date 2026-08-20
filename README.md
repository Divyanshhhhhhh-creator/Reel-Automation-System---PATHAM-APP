# UPSC Flashcards Reel Automation Engine 🚀

An end-to-end automated pipeline for generating, compositing, and publishing engaging 9:16 vertical video quizzes (Reels/Shorts) for UPSC aspirants.

## 🎯 Project Overview

This project automates the creation of educational content for social media. It fetches high-quality UPSC flashcard questions, dynamically renders beautiful UI frames (using custom glassmorphism and drop shadows), composites them into a fluid video with an animated timer, and automatically publishes the final video to Instagram Reels and YouTube Shorts.

## ✨ Key Features

- **Automated Content Sourcing**: Seamlessly fetches flashcards from the Paatham API, with a robust fallback to a local SQLite database if the API is unreachable.
- **Dynamic Image Rendering (`ImageEngine`)**: Uses Pillow to procedurally generate high-quality video frames. Features advanced design aesthetics including drop shadows, high-contrast typography, and a dynamic tracking timer bar.
- **Video Compositing (`VideoEngine`)**: Utilizes `moviepy` and `ffmpeg` to stitch frames together smoothly.
- **Social Media Integration (`SocialPublisher`)**: 
  - **YouTube Shorts**: Officially integrated via Google API OAuth flow.
  - **Instagram Reels**: Automated posting and tagging using `instagrapi`.
- **Fully Automated Pipeline**: Configured to run on a daily schedule without human intervention.

## 📂 Architecture & Project Structure

```text
├── app/
│   ├── main.py              # Application entry point and pipeline orchestrator
│   ├── config.py            # Environment configurations and constants
│   ├── models/
│   │   └── database.py      # SQLite schema for local flashcards and publishing logs
│   ├── services/
│   │   ├── image_engine.py  # Procedural frame generation (Pillow)
│   │   ├── video_engine.py  # Video compositing (MoviePy)
│   │   ├── publisher.py     # Social Media APIs (Instagram/YouTube)
│   │   └── db_selector.py   # Database fallback logic
├── output/                  # Final exported .mp4 video files (git-ignored)
├── temp/                    # Temporary image frames for compositing (git-ignored)
├── requirements.txt         # Python dependencies
└── .env                     # Environment variables & secrets (git-ignored)
```

## 🛠️ Setup & Installation

**1. Clone the repository and install dependencies:**
```powershell
pip install -r requirements.txt
```

**2. Configure Environment Variables:**
Create a `.env` file in the root directory with the following credentials:
```env
IG_USERNAME=your_instagram_username
IG_PASSWORD=your_instagram_password
```

**3. YouTube API Credentials (Optional):**
If you wish to upload to YouTube Shorts, place your OAuth 2.0 `client_secrets.json` from the Google Cloud Console into the root directory.

## 🚀 Usage

**Seed the local database (Fallback data):**
```powershell
$env:PYTHONIOENCODING="utf-8"; python -m app.main --seed-db
```

**Run the Automation Engine (Generate & Publish):**
```powershell
$env:PYTHONIOENCODING="utf-8"; python -m app.main
```
*(Note: Windows users should run the command with UTF-8 encoding enabled to support terminal emojis).*

## 🧪 Technical Stack
- **Python 3.12+**
- **Image Processing**: `Pillow`
- **Video Editing**: `moviepy`, `imageio[ffmpeg]`
- **Database**: `SQLAlchemy` (SQLite)
- **APIs**: `google-api-python-client`, `instagrapi`
