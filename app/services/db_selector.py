"""
Data Selector — Fetches and locks flashcard data from the database.

Handles:
  - Random unused flashcard selection
  - Specific flashcard retrieval by ID
  - Marking cards as used after reel generation
  - Database statistics
"""

from sqlalchemy import func
from app.models.database import Flashcard, get_session


def get_unused_flashcard(flashcard_id=None):
    """
    Fetch a flashcard from the database.

    If flashcard_id is given, fetches that specific card.
    Otherwise, picks a random unused card.
    Returns None if no suitable card is found.
    """
    session = get_session()
    try:
        if flashcard_id:
            card = session.query(Flashcard).filter(
                Flashcard.id == flashcard_id
            ).first()
        else:
            card = session.query(Flashcard).filter(
                Flashcard.is_used_for_reel == False
            ).order_by(func.random()).first()

        if card is None:
            return None

        # Expunge from session so we can use it after session closes
        session.expunge(card)
        return card
    finally:
        session.close()


def mark_as_used(flashcard_id):
    """Mark a flashcard as used for reel generation."""
    session = get_session()
    try:
        card = session.query(Flashcard).filter(
            Flashcard.id == flashcard_id
        ).first()
        if card:
            card.is_used_for_reel = True
            session.commit()
            print(f"   ✅ Flashcard {flashcard_id[:8]}... marked as used")
    finally:
        session.close()


def get_stats():
    """Return database statistics as a dict."""
    session = get_session()
    try:
        total = session.query(Flashcard).count()
        used = session.query(Flashcard).filter(Flashcard.is_used_for_reel == True).count()
        subjects = session.query(Flashcard.subject).distinct().count()
        return {
            "total": total,
            "used": used,
            "unused": total - used,
            "subjects": subjects,
        }
    finally:
        session.close()
