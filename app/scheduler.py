"""
24/7 Scheduler for UPSC Flashcards Reel Automation.
Runs as a background daemon, triggering reel generation and publishing
every day at the specified POST_TIME.
"""

import time
import schedule
import sys
from pathlib import Path

# Ensure project root is on sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.config import POST_TIME
from app.main import generate_reel, init_db
from app.services.publisher import SocialPublisher

def daily_job():
    print(f"\n[{time.strftime('%Y-%m-%d %H:%M:%S')}] ⏰ Scheduler triggered!")
    try:
        # Ensure database is initialized
        init_db()

        # Generate a reel and get the metadata
        path, card = generate_reel()
        
        if path is None or card is None:
            print("⚠️  Failed to generate reel. Maybe database is empty?")
            return

        print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] ✅ Reel ready for posting!")

        # Publish the reel
        publisher = SocialPublisher()
        publisher.publish_all(path, card)

        print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] 🎉 Daily job completed successfully!\n")
    except Exception as e:
        print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] ❌ ERROR during daily job: {e}\n")


def run_scheduler():
    print("=" * 50)
    print("  ⏰ UPSC FLASHCARDS SCHEDULER STARTING  ")
    print("=" * 50)
    print(f"  Target Post Time: {POST_TIME} everyday")
    print("  Press Ctrl+C to stop.")
    print("=" * 50 + "\n")

    # Schedule the job
    schedule.every().day.at(POST_TIME).do(daily_job)

    # Infinite loop
    try:
        while True:
            schedule.run_pending()
            time.sleep(60)  # Check every minute
    except KeyboardInterrupt:
        print("\n👋 Scheduler stopped manually.")


if __name__ == "__main__":
    run_scheduler()
