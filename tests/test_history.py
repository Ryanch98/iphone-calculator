import tempfile
import unittest
from pathlib import Path

from calculator.history import HistoryStore


class HistoryStoreTests(unittest.TestCase):
    def test_add_reload_and_clear(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "history.json"
            store = HistoryStore(path)
            store.add("2+2", "4")
            reloaded = HistoryStore(path)
            self.assertEqual(reloaded.entries, [{"expression": "2+2", "result": "4"}])
            reloaded.clear()
            self.assertEqual(HistoryStore(path).entries, [])


if __name__ == "__main__":
    unittest.main()
