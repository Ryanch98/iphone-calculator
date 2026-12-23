"""JSON persistence helpers for calculation history."""

import json
import os
import tempfile


def load_history(file_path):
    try:
        with open(file_path, "r", encoding="utf-8") as file:
            records = json.load(file)
        if isinstance(records, list):
            return [item for item in records if isinstance(item, dict) and "expression" in item and "result" in item]
    except (OSError, json.JSONDecodeError):
        pass
    return []


def save_history(records, file_path):
    folder = os.path.dirname(os.path.abspath(file_path))
    temporary_path = None
    try:
        with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=folder, delete=False) as file:
            json.dump(records, file, ensure_ascii=False, indent=4)
            temporary_path = file.name
        os.replace(temporary_path, file_path)
    finally:
        if temporary_path and os.path.exists(temporary_path):
            os.remove(temporary_path)


def add_history_record(records, expression, result, file_path, limit=100):
    records.append({"expression": expression, "result": str(result)})
    del records[:-limit]
    save_history(records, file_path)
