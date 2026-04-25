from __future__ import annotations

from pathlib import Path
import tempfile
import unittest

from openclaw_news.storage import Storage


class StorageTests(unittest.TestCase):
    def test_storage_initializes_and_seeds_defaults(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            db_path = Path(temp_dir) / "app.db"
            storage = Storage(db_path)
            storage.initialize()

            self.assertGreater(len(storage.list_languages()), 0)
            self.assertGreater(len(storage.list_sources()), 0)
            self.assertGreater(len(storage.list_keywords()), 0)
            self.assertTrue(storage.default_template().body)


if __name__ == "__main__":
    unittest.main()
