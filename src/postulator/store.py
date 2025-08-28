from __future__ import annotations
import json
import os
import tempfile
from pathlib import Path
from typing import Dict, List, Optional
import threading
from .models import Postulation

DATA_PATH = Path(__file__).resolve().parents[2] / "data" / "postulations.json"


class PostulationStore:
    def __init__(self, path: Path):
        self.path = path
        self.db: Dict[str, dict] = {}
        self._lock = threading.RLock()
        if path.exists():
            try:
                # Initial load before concurrent access begins
                self.db = json.loads(path.read_text())
            except Exception:
                self.db = {}
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("{}")

    def save(self) -> None:
        # Atomic write to prevent file corruption under concurrent writes
        with self._lock:
            data = json.dumps(self.db, indent=2, ensure_ascii=False)
            self.path.parent.mkdir(parents=True, exist_ok=True)
            fd, tmp_path = tempfile.mkstemp(prefix=self.path.stem + ".", suffix=".tmp", dir=str(self.path.parent))
            try:
                with os.fdopen(fd, "w", encoding="utf-8") as f:
                    f.write(data)
                os.replace(tmp_path, self.path)
            finally:
                # In case of exception before replace
                try:
                    if os.path.exists(tmp_path):
                        os.remove(tmp_path)
                except Exception:
                    pass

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
        with self._lock:
            self.db[pid] = data
        self.save()
        return self._from_data(data)

    def upsert_raw(self, data: dict) -> dict:
        pid = data.get("@id") or data.get("id")
        if not pid:
            raise ValueError("Postulation requires '@id'")
        with self._lock:
            self.db[pid] = data
        self.save()
        return data

    def get(self, pid: str) -> Optional[dict]:
        with self._lock:
            obj = self.db.get(pid)
            return obj if obj else None

    def list(self) -> List[dict]:
        with self._lock:
            return list(self.db.values())

    def update(self, pid: str, patch: dict) -> Optional[dict]:
        with self._lock:
            if pid not in self.db:
                return None
            self.db[pid].update(patch)
            updated = self.db[pid]
        self.save()
        return updated

    def search(self, q: str, fields=("title", "statement", "aliases")) -> List[str]:
        ql = q.lower()
        hits: List[str] = []
        with self._lock:
            items = list(self.db.items())
        for pid, obj in items:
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

    def update_atomic(self, pid: str, mutator) -> Optional[dict]:
        """Atomically apply a mutator function to a postulation and persist.

        The mutator will receive the current object dict and may mutate it in place
        or return a replacement dict. The whole operation is guarded by the store lock.
        """
        with self._lock:
            obj = self.db.get(pid)
            if obj is None:
                return None
            result = mutator(obj)
            if result is not None:
                obj = result
            self.db[pid] = obj
            # Persist while still holding the lock to keep write atomic relative to memory state
            data = json.dumps(self.db, indent=2, ensure_ascii=False)
            self.path.parent.mkdir(parents=True, exist_ok=True)
            fd, tmp_path = tempfile.mkstemp(prefix=self.path.stem + ".", suffix=".tmp", dir=str(self.path.parent))
            try:
                with os.fdopen(fd, "w", encoding="utf-8") as f:
                    f.write(data)
                os.replace(tmp_path, self.path)
            finally:
                try:
                    if os.path.exists(tmp_path):
                        os.remove(tmp_path)
                except Exception:
                    pass
            return obj

STORE = PostulationStore(DATA_PATH)
