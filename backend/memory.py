from typing import List, Dict
from datetime import datetime, timedelta

_sessions: Dict[str, dict] = {}
SESSION_TTL_HOURS = 2


def _cleanup_expired():
    cutoff = datetime.now() - timedelta(hours=SESSION_TTL_HOURS)
    expired = [sid for sid, data in _sessions.items() if data["last_active"] < cutoff]
    for sid in expired:
        del _sessions[sid]


def get_history(session_id: str) -> List[dict]:
    _cleanup_expired()
    if session_id not in _sessions:
        _sessions[session_id] = {"history": [], "last_active": datetime.now()}
    return _sessions[session_id]["history"]


def append_message(session_id: str, role: str, content: str):
    history = get_history(session_id)
    history.append({"role": role, "content": content})
    _sessions[session_id]["last_active"] = datetime.now()


def clear_session(session_id: str):
    if session_id in _sessions:
        _sessions[session_id]["history"] = []
        _sessions[session_id]["last_active"] = datetime.now()


def list_sessions() -> List[str]:
    _cleanup_expired()
    return list(_sessions.keys())
