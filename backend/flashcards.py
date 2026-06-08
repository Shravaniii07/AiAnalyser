import json
import os
from typing import List, Dict

# In-memory flashcard store: { session_id: [ {front, back, topic}, ... ] }
_flashcards: Dict[str, List[dict]] = {}

FLASHCARDS_DIR = os.path.join(os.path.dirname(__file__), "flashcards")


def _ensure_dir():
    os.makedirs(FLASHCARDS_DIR, exist_ok=True)


def add_flashcards(session_id: str, cards: List[dict]):
    """
    Adds a list of flashcards to a session.
    Each card must have: { "front": str, "back": str, "topic": str }
    """
    if session_id not in _flashcards:
        _flashcards[session_id] = []
    _flashcards[session_id].extend(cards)
    _persist(session_id)


def get_flashcards(session_id: str) -> List[dict]:
    """Returns all flashcards for a session."""
    # Try loading from disk if not in memory
    if session_id not in _flashcards:
        _load(session_id)
    return _flashcards.get(session_id, [])


def clear_flashcards(session_id: str):
    """Clears all flashcards for a session."""
    _flashcards[session_id] = []
    _persist(session_id)


def get_all_flashcards() -> List[dict]:
    """Returns all flashcards across all sessions (for global view)."""
    all_cards = []
    for cards in _flashcards.values():
        all_cards.extend(cards)
    return all_cards


def parse_flashcards_from_text(raw_text: str, topic: str) -> List[dict]:
    """
    Parses flashcards from AI-generated text.
    Expected format per card:
        Q: <question>
        A: <answer>
    """
    cards = []
    lines = raw_text.strip().split("\n")
    front = None

    for line in lines:
        line = line.strip()
        if line.lower().startswith("q:"):
            front = line[2:].strip()
        elif line.lower().startswith("a:") and front:
            back = line[2:].strip()
            if front and back:
                cards.append({"front": front, "back": back, "topic": topic})
            front = None

    return cards


def _persist(session_id: str):
    """Saves flashcards to disk as JSON."""
    _ensure_dir()
    path = os.path.join(FLASHCARDS_DIR, f"{session_id}.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(_flashcards.get(session_id, []), f, indent=2)


def _load(session_id: str):
    """Loads flashcards from disk if available."""
    _ensure_dir()
    path = os.path.join(FLASHCARDS_DIR, f"{session_id}.json")
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            _flashcards[session_id] = json.load(f)
