import os
from pathlib import Path

try:
    from instagrapi import Client as InstaClient
    from instagrapi.exceptions import ClientError
    INSTAGRAPI_AVAILABLE = True
except ImportError:
    INSTAGRAPI_AVAILABLE = False
    InstaClient = None
    print("Warning: instagrapi not installed, Instagram posting disabled.")

# YouTube API imports
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials

from app.config import IG_USERNAME, IG_PASSWORD, HASHTAGS, BASE_HASHTAGS, BASE_DIR

class SocialPublisher:
    """Handles automated posting to social media platforms."""

    def __init__(self):
        self.ig_client = None
        
        # YouTube Setup
        self.yt_scopes = ["https://www.googleapis.com/auth/youtube.upload"]
        self.yt_client_secrets = BASE_DIR / "client_secrets.json"
        self.yt_credentials = BASE_DIR / "yt_credentials.json"

    def generate_caption(self, flashcard):
        """Generates an engaging, SEO-optimized caption based on the flashcard."""
        subject = getattr(flashcard, "subject", "default")
        
        # Get specific hashtags or fallback to default
        subject_tags = HASHTAGS.get(subject, HASHTAGS["default"])
        
        caption = (
            f"📚 UPSC Daily Quiz: {subject}\n\n"
            f"Test your knowledge! Did you get the answer right before the timer ran out? "
            f"Let us know in the comments below! 👇\n\n"
            f"Save this reel for your revision and follow us for daily UPSC content. 🎯\n\n"
            f".\n.\n.\n"
            f"{subject_tags} {BASE_HASHTAGS}"
        )
        return caption

    def post_to_instagram(self, video_path, caption):
        """Uploads a reel to Instagram using instagrapi."""
        if not IG_USERNAME or not IG_PASSWORD:
            print("⚠️  Instagram credentials not found in .env. Skipping IG upload.")
            return False

        try:
            print(f"📸 Logging into Instagram as {IG_USERNAME}...")
            
            # Lazy initialize to save time if not used
            if not self.ig_client:
                self.ig_client = InstaClient()
                
                # Setup delay to avoid ban (bot detection)
                self.ig_client.delay_range = [1, 3] 
                
                # Load previous session if exists to avoid repeated logins
                session_file = BASE_DIR / "ig_session.json"
                if session_file.exists():
                    self.ig_client.load_settings(session_file)
                
                self.ig_client.login(IG_USERNAME, IG_PASSWORD)
                self.ig_client.dump_settings(session_file)

            print(f"📸 Uploading reel to Instagram...")
            media = self.ig_client.clip_upload(
                str(video_path),
                caption,
                extra_data={
                    "custom_accessibility_caption": "UPSC flashcard question and answer",
                    "like_and_view_counts_disabled": 0,
                    "disable_comments": 0,
                }
            )
            print(f"✅ Successfully posted to Instagram! Media ID: {media.pk}")
            return True
            
        except Exception as e:
            print(f"❌ Failed to post to Instagram: {e}")
            return False

    def post_to_youtube_shorts(self, video_path, title, description):
        """Uploads a reel to YouTube Shorts using the official Google API."""
        if not self.yt_client_secrets.exists():
            print("⚠️  YouTube client_secrets.json not found. Skipping YT upload.")
            print("   💡 Download it from Google Cloud Console and place it in the root directory.")
            return False

        try:
            print(f"▶️  Authenticating with YouTube API...")
            creds = None
            if self.yt_credentials.exists():
                creds = Credentials.from_authorized_user_file(str(self.yt_credentials), self.yt_scopes)
            
            # If there are no (valid) credentials available, let the user log in.
            if not creds or not creds.valid:
                if creds and creds.expired and creds.refresh_token:
                    creds.refresh(Request())
                else:
                    flow = InstalledAppFlow.from_client_secrets_file(
                        str(self.yt_client_secrets), self.yt_scopes)
                    creds = flow.run_local_server(port=0)
                
                # Save the credentials for the next run
                with open(self.yt_credentials, 'w') as f:
                    f.write(creds.to_json())

            youtube = build("youtube", "v3", credentials=creds)

            # Ensure title includes #Shorts and is under 100 chars
            yt_title = f"{title[:80]} #Shorts #UPSC"
            
            # Add Shorts hashtags to description
            yt_desc = f"{description}\n\n#Shorts #UPSC #IAS #DailyQuiz"

            print(f"▶️  Uploading video to YouTube Shorts...")
            body = {
                "snippet": {
                    "title": yt_title,
                    "description": yt_desc,
                    "tags": ["UPSC", "IAS", "Shorts", "Education", "Quiz"],
                    "categoryId": "27"  # Education category
                },
                "status": {
                    "privacyStatus": "public",  # set to "private" for testing
                    "selfDeclaredMadeForKids": False
                }
            }

            media_file = MediaFileUpload(str(video_path), chunksize=-1, resumable=True, mimetype="video/mp4")
            
            request = youtube.videos().insert(
                part=",".join(body.keys()),
                body=body,
                media_body=media_file
            )
            
            response = request.execute()
            print(f"✅ Successfully posted to YouTube Shorts! Video ID: {response['id']}")
            return True

        except Exception as e:
            print(f"❌ Failed to post to YouTube: {e}")
            return False

    def publish_all(self, video_path, flashcard):
        """Convenience method to post to all configured platforms."""
        print(f"\n🚀 Starting Publishing Engine...")
        
        caption = self.generate_caption(flashcard)
        subject = getattr(flashcard, "subject", "UPSC Quiz")
        
        # 1. Instagram
        self.post_to_instagram(video_path, caption)
        
        # 2. YouTube
        title = f"UPSC Daily Challenge: {subject}"
        self.post_to_youtube_shorts(video_path, title, caption)
        
        print(f"🏁 Publishing completed.")
