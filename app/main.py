"""
UPSC Flashcards Reel Automation — Main Orchestrator

This is the CLI entry point that orchestrates the full pipeline:
  DB Fetch → Image Render → Video Composite → Output

Usage:
    python -m app.main                        # Generate one reel (random card)
    python -m app.main --seed-db              # Seed database first, then generate
    python -m app.main --stats                # Show database statistics
    python -m app.main --id <flashcard_id>    # Generate for a specific card
    python -m app.main --batch 5              # Generate 5 reels in sequence
"""

import argparse
import sys
import time
from pathlib import Path

# Ensure project root is on sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.config import OUTPUT_DIR, TEMP_DIR
from app.models.database import init_db, seed_flashcards
from app.services.db_selector import mark_as_used, get_stats
from app.services.paatham_api import PaathamAPI
from app.services.image_engine import ImageEngine
from app.services.video_engine import VideoEngine
from app.services.publisher import SocialPublisher


def generate_reel(flashcard_id=None):
    """Execute the full reel generation pipeline for one flashcard."""

    print("\n" + "=" * 62)
    print("  🎬  UPSC FLASHCARDS REEL AUTOMATION ENGINE")
    print("=" * 62)

    start = time.time()

    # ── Step 1: Fetch flashcard ──────────────────────────────────────
    print("\n📋 Step 1/4 — Fetching flashcard from Paatham API...")
    api = PaathamAPI()
    card = api.get_random_question()
    if card is None:
        print("   ⚠️ Failed to fetch question from Paatham API. Falling back to local database...")
        from app.services.db_selector import get_unused_flashcard
        card = get_unused_flashcard(flashcard_id)
        if card is None:
            print("   ❌ No unused flashcards left in local database!")
            return None, None

    print(f"   📂 Subject:  {card.subject}")
    print(f"   ❓ Question: {card.question[:75]}...")
    print(f"   ✅ Answer:   {card.explanation[:75]}...")

    # ── Step 2: Generate image frames ────────────────────────────────
    print("\n🎨 Step 2/4 — Rendering image frames (Pillow)...")
    engine = ImageEngine()
    frames = engine.generate_all_frames(card)
    print(f"   ✅ Question frame → {Path(frames['question']['base']).name}")
    print(f"   ✅ Answer frame   → {Path(frames['answer']).name}")
    print(f"   ✅ CTA frame      → {Path(frames['cta']).name}")

    # ── Step 3: Composite video ──────────────────────────────────────
    print("\n🎬 Step 3/4 — Compositing video (FFmpeg)...")
    video = VideoEngine()
    output_path = video.create_reel(frames, card.id[:8])

    # ── Step 4: Mark as used ─────────────────────────────────────────
    print("\n📝 Step 4/4 — Logging usage...")
    # mark_as_used(card.id)  # Disabled for API integration demo

    # ── Summary ──────────────────────────────────────────────────────
    elapsed = time.time() - start
    print("\n" + "=" * 62)
    print("  ✅  REEL GENERATED SUCCESSFULLY!")
    print("=" * 62)
    print(f"   📁 File:       {output_path}")
    print(f"   ⏱️  Time:       {elapsed:.1f} seconds")
    print(f"   📐 Resolution: {engine.W}×{engine.H} (9:16)")
    print(f"   📊 Subject:    {card.subject}")
    print(f"   🆔 Card ID:    {card.id[:8]}...")
    print("=" * 62 + "\n")

    return output_path, card


def show_stats():
    """Display database statistics."""
    stats = get_stats()
    print("\n📊 Database Statistics")
    print("─" * 35)
    print(f"   Total flashcards : {stats['total']}")
    print(f"   Used for reels   : {stats['used']}")
    print(f"   Available        : {stats['unused']}")
    print(f"   Subjects         : {stats['subjects']}")
    print()


def main():
    parser = argparse.ArgumentParser(
        description="UPSC Flashcards Reel Automation Engine",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--seed-db", action="store_true", help="Initialize and seed the database with sample data")
    parser.add_argument("--id", type=str, help="Generate reel for a specific flashcard ID")
    parser.add_argument("--stats", action="store_true", help="Show database statistics")
    parser.add_argument("--batch", type=int, default=1, help="Number of reels to generate (default: 1)")
    parser.add_argument("--post", action="store_true", help="Post generated reels to social media")

    args = parser.parse_args()

    # Always ensure tables exist
    init_db()

    if args.seed_db:
        seed_flashcards()

    if args.stats:
        show_stats()
        return

    # Generate reels
    generated = []
    
    publisher = SocialPublisher() if args.post else None

    for i in range(args.batch):
        if args.batch > 1:
            print(f"\n{'─'*40}")
            print(f"  Reel {i + 1} of {args.batch}")
            print(f"{'─'*40}")
        path, card = generate_reel(args.id)
        if path is None:
            break
        
        if args.post:
            publisher.publish_all(path, card)
            
        generated.append(path)

    # Final summary for batch
    if len(generated) > 1:
        print(f"\n🎉 Batch complete! Generated {len(generated)} reels:")
        for p in generated:
            print(f"   📹 {p}")
    elif len(generated) == 0:
        print("\n⚠️  No reels generated. Seed the database first: python -m app.main --seed-db")


if __name__ == "__main__":
    main()
