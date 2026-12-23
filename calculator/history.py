"""JSON-backed calculation history storage."""

from __future__ import annotations

import json
from pathlib import Path
from typing import TypedDict


class HistoryEntry(TypedDict):
    expression: str
    result: str


class HistoryStore:
    def __init__(self, file_path: str | Path):
        self.file_path = Path(file_path)
        self.entries: list[HistoryEntry] = []
        self.load()

    def load(self) -> list[HistoryEntry]:
        try:
            data = json.loads(self.file_path.read_text(encoding="utf-8"))
            if isinstance(data, list):
                self.entries = [
                    {"expression": str(item["expression"]), "result": str(item["result"])}
                    for item in data
                    if isinstance(item, dict) and "expression" in item and "result" in item
                ]
            else:
                self.entries = []
        except (OSError, json.JSONDecodeError, TypeError, KeyError):
            self.entries = []
        return self.entries

    def add(self, expression: str, result: str) -> None:
        self.entries.append({"expression": expression, "result": result})
        self.save()

    def clear(self) -> None:
        self.entries.clear()
        self.save()

    def save(self) -> None:
        self.file_path.parent.mkdir(parents=True, exist_ok=True)
        temporary_path = self.file_path.with_suffix(self.file_path.suffix + ".tmp")
        temporary_path.write_text(
            json.dumps(self.entries, ensure_ascii=False, indent=4), encoding="utf-8"
        )
        temporary_path.replace(self.file_path)
