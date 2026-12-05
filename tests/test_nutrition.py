import unittest

from food_app.config import FOOD_CLASSES
from food_app.nutrition import NUTRITION_PER_100G, estimate


class NutritionTests(unittest.TestCase):
    def test_reference_values_cover_the_101_model_classes(self):
        self.assertEqual(len(FOOD_CLASSES), 101)
        self.assertEqual(set(FOOD_CLASSES), set(NUTRITION_PER_100G))

    def test_portion_estimate_scales_all_nutrients(self):
        per_100g = estimate("pizza", 100)
        per_200g = estimate("pizza", 200)
        for nutrient, value in per_100g.items():
            self.assertEqual(per_200g[nutrient], round(value * 2, 1))


if __name__ == "__main__":
    unittest.main()
