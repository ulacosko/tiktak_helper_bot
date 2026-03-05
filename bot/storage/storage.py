import json
from pathlib import Path
from datetime import datetime
from typing import Optional

DATA_DIR = Path(__file__).resolve().parent.parent.parent / "data"
DATA_DIR.mkdir(exist_ok=True)


def _user_file(user_id: int) -> Path:
    return DATA_DIR / f"deadlines_{user_id}.json"


def _serialize(deadlines: list[dict]) -> list[dict]:
    return [{"id": d["id"], "subject": d["subject"], "date": d["date"], "description": d["description"]} for d in deadlines]


def _deserialize(raw: list) -> list[dict]:
    return [{"id": d["id"], "subject": d["subject"], "date": d["date"], "description": d["description"]} for d in raw]


class DeadlineStorage:
    def __init__(self, user_id: int):
        self.user_id = user_id
        self._path = _user_file(user_id)
        self._data: list[dict] = []
        self._load()

    def _load(self) -> None:
        if not self._path.exists():
            self._data = []
            return
        with open(self._path, "r", encoding="utf-8") as f:
            self._data = _deserialize(json.load(f))

    def _save(self) -> None:
        with open(self._path, "w", encoding="utf-8") as f:
            json.dump(_serialize(self._data), f, ensure_ascii=False, indent=2)

    def add(self, subject: str, date_str: str, description: str) -> dict:
        new_id = max((d["id"] for d in self._data), default=0) + 1
        entry = {"id": new_id, "subject": subject, "date": date_str, "description": description}
        self._data.append(entry)
        self._data.sort(key=lambda x: x["date"])
        self._save()
        return entry

    def list_sorted(self) -> list[dict]:
        return sorted(self._data, key=lambda x: x["date"])

    def delete(self, num: int) -> Optional[dict]:
        sorted_list = self.list_sorted()
        if num < 1 or num > len(sorted_list):
            return None
        entry = sorted_list[num - 1]
        self._data = [d for d in self._data if d["id"] != entry["id"]]
        self._save()
        return entry
