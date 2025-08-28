from __future__ import annotations
import json
from pathlib import Path
from typing import Dict, List, Optional
from .models import Postulation

DATA_PATH = Path(__file__).resolve().parents[2] / "data" / "postulations.json"


class PostulationStore:
    def __init__(self, path: Path):
        self.path = path
        self.db: Dict[str, dict] = {}
        if path.exists():
            try:
                self.db = json.loads(path.read_text())
            except Exception:
                self.db = {}
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("{}")

    def save(self) -> None:
        self.path.write_text(json.dumps(self.db, indent=2, ensure_ascii=False))

    def _to_data(self, obj) -> dict:
        # Support Pydantic v2, v1, dataclasses, and plain dict-like
        if hasattr(obj, "model_dump"):
            try:
                return obj.model_dump(by_alias=True, exclude_none=True)
            except TypeError:
                return obj.model_dump()
        if hasattr(obj, "dict"):
            try:
                return obj.dict(by_alias=True, exclude_none=True)
            except TypeError:
                return obj.dict()
        if hasattr(obj, "__dict__"):
            return obj.__dict__
        return dict(obj)

    def _from_data(self, data: dict) -> Postulation:
        if hasattr(Postulation, "model_validate"):
            return Postulation.model_validate(data)
        return Postulation(**data)

    def upsert(self, p: Postulation) -> Postulation:
        data = self._to_data(p)
        pid = data.get("@id") or data.get("id") or getattr(p, "id", None) or getattr(p, "@id", None)
        if not pid:
            raise ValueError("Postulation requires '@id'")
        self.db[pid] = data
        self.save()
        return self._from_data(data)

    def upsert_raw(self, data: dict) -> dict:
        pid = data.get("@id") or data.get("id")
        if not pid:
            raise ValueError("Postulation requires '@id'")
        self.db[pid] = data
        self.save()
        return data

    def get(self, pid: str) -> Optional[dict]:
        obj = self.db.get(pid)
        return obj if obj else None

    def list(self) -> List[dict]:
        return list(self.db.values())

    def update(self, pid: str, patch: dict) -> Optional[dict]:
        if pid not in self.db:
            return None
        self.db[pid].update(patch)
        self.save()
        return self.db[pid]

    def search(self, q: str, fields=("title", "statement", "aliases")) -> List[str]:
        ql = q.lower()
        hits: List[str] = []
        for pid, obj in self.db.items():
            parts: List[str] = []
            for f in fields:
                v = obj.get(f, "")
                if isinstance(v, list):
                    parts.extend(map(str, v))
                else:
                    parts.append(str(v))
            text = " ".join(parts).lower()
            if ql in text:
                hits.append(pid)
        return hits


STORE = PostulationStore(DATA_PATH)
