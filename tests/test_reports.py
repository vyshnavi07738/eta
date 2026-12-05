import unittest
from datetime import date

from food_app.reports import build_pdf


class ReportTests(unittest.TestCase):
    def test_pdf_report_is_generated_with_or_without_food_entries(self):
        today = date.today()
        empty_report = build_pdf([], today, today)
        populated_report = build_pdf(
            [{
                "created_at": today.isoformat(), "meal": "Lunch", "food_name": "pizza",
                "serving_g": 150, "calories": 399, "protein": 16.5, "carbs": 49.5,
                "fat": 15, "fiber": 3.5,
            }],
            today,
            today,
        )

        self.assertTrue(empty_report.startswith(b"%PDF-"))
        self.assertTrue(populated_report.startswith(b"%PDF-"))
        self.assertGreater(len(populated_report), len(empty_report))


if __name__ == "__main__":
    unittest.main()
