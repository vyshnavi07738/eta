import os
import tempfile
import unittest
from datetime import date

from food_app import database


class DatabaseTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.original_db_path = database.DB_PATH
        database.DB_PATH = os.path.join(self.temp_dir.name, "test.db")
        database.initialize_db()

    def tearDown(self):
        database.DB_PATH = self.original_db_path
        self.temp_dir.cleanup()

    def test_recognition_and_diary_entry_round_trip(self):
        recognition_id = database.add_recognition(
            "pizza", 0.91, '[{"name":"pizza","confidence":0.91}]', b"test-image",
        )
        nutrients = {"calories": 399, "protein": 16.5, "carbs": 49.5, "fat": 15, "fiber": 3.5}
        database.add_food_entry("pizza", "Lunch", 150, nutrients, b"test-image", recognition_id)

        entry = database.entries_for_day(date.today())[0]
        history = database.recognition_history()

        self.assertEqual(entry["meal"], "Lunch")
        self.assertEqual(entry["serving_g"], 150)
        self.assertEqual(history[0]["id"], recognition_id)
        self.assertEqual(history[0]["calories"], 399)

    def test_delete_removes_diary_entry(self):
        nutrients = {"calories": 100, "protein": 3, "carbs": 20, "fat": 2, "fiber": 1}
        entry_id = database.add_food_entry("apple_pie", "Snacks", 50, nutrients)

        database.delete_entry(entry_id)

        self.assertEqual(database.entries_for_day(), [])


if __name__ == "__main__":
    unittest.main()
