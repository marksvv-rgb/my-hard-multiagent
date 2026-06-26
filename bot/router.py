import json
import os

TOPICS_FILE = "data/topics.json"

ROLES = ["orchestrator", "marketer", "copywriter", "designer"]

ROLE_NAMES = {
    "orchestrator": "Главный (Оркестратор)",
    "marketer": "Маркетолог",
    "copywriter": "Копирайтер",
    "designer": "Дизайнер",
}


def _load() -> dict:
    if not os.path.exists(TOPICS_FILE):
        return {}
    with open(TOPICS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def _save(data: dict) -> None:
    os.makedirs("data", exist_ok=True)
    with open(TOPICS_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def get_role(thread_id: int | None) -> str | None:
    key = str(thread_id) if thread_id is not None else "general"
    return _load().get(key)


def register(thread_id: int | None, role: str) -> bool:
    if role not in ROLES:
        return False
    key = str(thread_id) if thread_id is not None else "general"
    data = _load()
    data[key] = role
    _save(data)
    return True
