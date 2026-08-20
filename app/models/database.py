"""
Database models and seed data for UPSC Flashcards.

Tables:
  - Flashcard: Stores Q&A pairs with subject/difficulty metadata
  - ReelPublishLog: Tracks publishing history per platform

Uses SQLite for Day-1 speed (swappable to PostgreSQL by changing DATABASE_URL).
"""

import uuid
from datetime import datetime

from sqlalchemy import (
    create_engine, Column, String, Text, Boolean,
    DateTime, ForeignKey, Index
)
from sqlalchemy.orm import declarative_base, sessionmaker, relationship

from app.config import DATABASE_URL

# ─── Engine & Session ─────────────────────────────────────────────────────
Base = declarative_base()
engine = create_engine(DATABASE_URL, echo=False)
SessionLocal = sessionmaker(bind=engine)


# ─── Models ───────────────────────────────────────────────────────────────
class Flashcard(Base):
    __tablename__ = "flashcards"

    id               = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    question_text    = Column(Text, nullable=False)
    answer_text      = Column(Text, nullable=False)
    subject          = Column(String(100), nullable=False, index=True)
    difficulty       = Column(String(20), default="medium")
    is_used_for_reel = Column(Boolean, default=False, index=True)
    created_at       = Column(DateTime, default=datetime.utcnow)

    publish_logs = relationship("ReelPublishLog", back_populates="flashcard")

    def __repr__(self):
        return f"<Flashcard({self.subject}: {self.question_text[:50]}...)>"

    @property
    def question(self):
        return self.question_text
        
    @property
    def explanation(self):
        return self.answer_text


class ReelPublishLog(Base):
    __tablename__ = "reel_publish_logs"

    id            = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    flashcard_id  = Column(String(36), ForeignKey("flashcards.id"), nullable=False)
    platform      = Column(String(20), nullable=False)   # INSTAGRAM | YOUTUBE | FACEBOOK
    post_url      = Column(String(500), nullable=True)
    video_path    = Column(String(500), nullable=True)
    status        = Column(String(20), default="PENDING") # PENDING | SUCCESS | FAILED
    error_log     = Column(Text, nullable=True)
    created_at    = Column(DateTime, default=datetime.utcnow)

    flashcard = relationship("Flashcard", back_populates="publish_logs")


# ─── Helpers ──────────────────────────────────────────────────────────────
def init_db():
    """Create all tables if they don't exist."""
    Base.metadata.create_all(engine)
    print("✅ Database initialized")


def get_session():
    """Return a new database session."""
    return SessionLocal()


# ─── Seed Data ────────────────────────────────────────────────────────────
SEED_FLASHCARDS = [
    # ── Indian Polity ──────────────────────────────────────────────────
    {
        "question_text": "Which article of the Indian Constitution abolishes untouchability?",
        "answer_text": "Article 17 abolishes untouchability and forbids its practice in any form. It is a Fundamental Right under Part III of the Constitution.",
        "subject": "Indian Polity",
        "difficulty": "easy",
    },
    {
        "question_text": "What is the significance of the 42nd Constitutional Amendment Act, 1976?",
        "answer_text": "Known as the 'Mini Constitution', it added 'Socialist', 'Secular', and 'Integrity' to the Preamble. It also introduced Fundamental Duties under Article 51A.",
        "subject": "Indian Polity",
        "difficulty": "medium",
    },
    {
        "question_text": "Who appoints the Chief Election Commissioner of India?",
        "answer_text": "The Chief Election Commissioner is appointed by the President of India under Article 324. The CEC can only be removed through a process similar to impeachment.",
        "subject": "Indian Polity",
        "difficulty": "easy",
    },
    {
        "question_text": "What is the 'Basic Structure Doctrine' of the Indian Constitution?",
        "answer_text": "Established in the Kesavananda Bharati case (1973), it holds that Parliament cannot amend the 'basic structure' of the Constitution — including supremacy of the Constitution, republican form of government, and separation of powers.",
        "subject": "Indian Polity",
        "difficulty": "hard",
    },
    {
        "question_text": "What is the difference between a Money Bill and a Finance Bill?",
        "answer_text": "A Money Bill deals exclusively with taxation and government spending (Article 110) and can only be introduced in Lok Sabha. A Finance Bill is broader and may include provisions beyond Article 110.",
        "subject": "Indian Polity",
        "difficulty": "hard",
    },

    # ── History ────────────────────────────────────────────────────────
    {
        "question_text": "What was the immediate cause of the Revolt of 1857?",
        "answer_text": "The introduction of Enfield rifle cartridges greased with cow and pig fat. Soldiers had to bite these cartridges, offending both Hindu and Muslim sepoys.",
        "subject": "History",
        "difficulty": "easy",
    },
    {
        "question_text": "Who founded the Indian National Army (INA) and what was its motto?",
        "answer_text": "The INA was first organized by Captain Mohan Singh in 1942 and later led by Subhas Chandra Bose. Its motto was 'Ittehad, Itmad aur Qurbani' (Unity, Faith, and Sacrifice).",
        "subject": "History",
        "difficulty": "medium",
    },
    {
        "question_text": "What was the significance of the Dandi March of 1930?",
        "answer_text": "Led by Mahatma Gandhi, the 240-mile march protested the British salt tax. Gandhi broke the salt law on April 6, 1930, at Dandi beach, launching the Civil Disobedience Movement.",
        "subject": "History",
        "difficulty": "easy",
    },
    {
        "question_text": "What was the Cabinet Mission Plan of 1946?",
        "answer_text": "A three-member mission proposed a united India with a weak centre. It rejected the demand for Pakistan but proposed a three-tier federal structure with grouping of provinces.",
        "subject": "History",
        "difficulty": "hard",
    },
    {
        "question_text": "Who was the first Governor-General of independent India?",
        "answer_text": "Lord Mountbatten was the first Governor-General (1947-48), succeeded by C. Rajagopalachari — the first and last Indian to hold the post.",
        "subject": "History",
        "difficulty": "easy",
    },

    # ── Geography ─────────────────────────────────────────────────────
    {
        "question_text": "What causes the Indian Monsoon?",
        "answer_text": "The Indian Monsoon is caused by differential heating of land and sea, the position of the ITCZ, and the Tibetan Plateau effect. The Southwest Monsoon (June-Sept) brings 75% of India's annual rainfall.",
        "subject": "Geography",
        "difficulty": "medium",
    },
    {
        "question_text": "Which river is known as the 'Sorrow of Bihar' and why?",
        "answer_text": "The Kosi River — because of its frequent, devastating floods and tendency to change course. It carries enormous silt loads from Nepal into North Bihar.",
        "subject": "Geography",
        "difficulty": "easy",
    },
    {
        "question_text": "What is the significance of the Tropic of Cancer in India?",
        "answer_text": "The Tropic of Cancer (23.5°N) passes through 8 states: Gujarat, Rajasthan, Madhya Pradesh, Chhattisgarh, Jharkhand, West Bengal, Tripura, and Mizoram. It divides India into tropical and subtropical zones.",
        "subject": "Geography",
        "difficulty": "easy",
    },
    {
        "question_text": "Where are coral reefs found in India?",
        "answer_text": "Gulf of Kutch, Gulf of Mannar, Andaman & Nicobar Islands, and Lakshadweep. Lakshadweep has atoll-type reefs while Gulf of Kutch has fringing reefs.",
        "subject": "Geography",
        "difficulty": "medium",
    },
    {
        "question_text": "Name the major passes in the Western Ghats.",
        "answer_text": "Thal Ghat (Mumbai-Nashik), Bhor Ghat (Mumbai-Pune), and Pal Ghat (Kerala-Tamil Nadu). Pal Ghat is the largest gap, allowing moisture-laden winds to pass through.",
        "subject": "Geography",
        "difficulty": "medium",
    },

    # ── Economics ──────────────────────────────────────────────────────
    {
        "question_text": "What is the Goods and Services Tax (GST) and when was it implemented?",
        "answer_text": "GST is a comprehensive indirect tax implemented on July 1, 2017 via the 101st Constitutional Amendment. It replaced multiple taxes (VAT, excise, service tax) with a unified structure.",
        "subject": "Economics",
        "difficulty": "easy",
    },
    {
        "question_text": "What is the difference between Fiscal Deficit and Revenue Deficit?",
        "answer_text": "Fiscal Deficit = Total Expenditure - Total Revenue (excl. borrowings). Revenue Deficit = Revenue Expenditure - Revenue Receipts. Fiscal deficit shows total borrowing needs; Revenue deficit shows the gap in current income vs. spending.",
        "subject": "Economics",
        "difficulty": "hard",
    },
    {
        "question_text": "What is NITI Aayog and how does it differ from the Planning Commission?",
        "answer_text": "NITI Aayog (est. 2015) replaced the Planning Commission. Unlike the Commission, which allocated funds, NITI Aayog is a think tank providing strategic policy direction and promoting cooperative federalism.",
        "subject": "Economics",
        "difficulty": "medium",
    },

    # ── Environment ───────────────────────────────────────────────────
    {
        "question_text": "What is the difference between a National Park and a Wildlife Sanctuary?",
        "answer_text": "National Parks have the highest protection — no human activity is permitted. Wildlife Sanctuaries allow limited activities like grazing with permission. Both are established under the Wildlife Protection Act, 1972.",
        "subject": "Environment",
        "difficulty": "easy",
    },
    {
        "question_text": "What are Ramsar Sites?",
        "answer_text": "Wetlands of international importance designated under the Ramsar Convention (1971). India has 75+ Ramsar Sites including Chilika Lake (Odisha), Wular Lake (J&K), and Loktak Lake (Manipur).",
        "subject": "Environment",
        "difficulty": "medium",
    },
    {
        "question_text": "What is the National Action Plan on Climate Change (NAPCC)?",
        "answer_text": "Launched in 2008, NAPCC outlines India's climate strategy through 8 National Missions: Solar, Energy Efficiency, Sustainable Habitat, Water, Sustaining Himalayan Ecosystem, Green India, Sustainable Agriculture, and Strategic Knowledge.",
        "subject": "Environment",
        "difficulty": "medium",
    },

    # ── Science & Technology ──────────────────────────────────────────
    {
        "question_text": "What was Chandrayaan-3's historic achievement?",
        "answer_text": "Chandrayaan-3 (2023) successfully soft-landed the Vikram lander near the Moon's south pole on August 23, 2023, making India the 4th country to land on the Moon and the first near the south pole.",
        "subject": "Science & Technology",
        "difficulty": "easy",
    },
    {
        "question_text": "What is India's Nuclear Doctrine?",
        "answer_text": "India follows a 'No First Use' (NFU) policy with 'Credible Minimum Deterrence'. India will not use nuclear weapons first but will respond with massive retaliation if attacked. Adopted in 2003.",
        "subject": "Science & Technology",
        "difficulty": "medium",
    },

    # ── Art & Culture ─────────────────────────────────────────────────
    {
        "question_text": "What are the main features of Gandhara and Mathura schools of art?",
        "answer_text": "Gandhara Art (NW India) shows Greek-Roman influence — realistic features, wavy hair, spiritual expressions. Mathura Art (UP) is purely Indian — smiling Buddha, red sandstone, indigenous ornamentation.",
        "subject": "Art & Culture",
        "difficulty": "medium",
    },
    {
        "question_text": "Name the eight classical dance forms of India.",
        "answer_text": "Bharatanatyam (Tamil Nadu), Kathak (North India), Kathakali (Kerala), Mohiniyattam (Kerala), Odissi (Odisha), Kuchipudi (Andhra Pradesh), Manipuri (Manipur), and Sattriya (Assam).",
        "subject": "Art & Culture",
        "difficulty": "easy",
    },
]


def seed_flashcards():
    """Populate the database with sample UPSC flashcards."""
    session = get_session()
    try:
        existing = session.query(Flashcard).count()
        if existing > 0:
            print(f"ℹ️  Database already has {existing} flashcards — skipping seed.")
            return

        for data in SEED_FLASHCARDS:
            session.add(Flashcard(**data))

        session.commit()
        print(f"✅ Seeded {len(SEED_FLASHCARDS)} UPSC flashcards across multiple subjects")
    finally:
        session.close()
