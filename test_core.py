import tempfile
import unittest
from pathlib import Path

from core import MealDB, planner_totals, recommend_dishes


class MobileCoreTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.db = MealDB(Path(self.temp.name) / "test.db", seed=True)

    def tearDown(self):
        self.temp.cleanup()

    def test_seed_search(self):
        self.assertEqual(len(self.db.list_dishes()), 24)
        self.assertEqual(len(self.db.list_dishes(q="鸡胸")), 3)

    def test_add_edit_delete(self):
        dish_id = self.db.save_dish({
            "name": "新品盖饭", "canteen": "第三食堂", "category": "主食",
            "meal_type": "午餐", "price": 12.5, "calories": 600, "protein": 25,
            "fat": 16, "carbs": 80, "spicy": False, "tags": "高蛋白", "rating": 4.5,
        })
        self.assertEqual(self.db.get_dish(dish_id)["price"], 12.5)
        item = self.db.get_dish(dish_id)
        item["price"] = 13.0
        self.db.save_dish(item, dish_id)
        self.assertEqual(self.db.get_dish(dish_id)["price"], 13.0)
        self.db.delete_dish(dish_id)
        self.assertIsNone(self.db.get_dish(dish_id))

    def test_recommend_filters(self):
        results = recommend_dishes(self.db.list_dishes(), "午餐", 12, "减脂", True, True)
        self.assertTrue(results)
        self.assertTrue(all(d["price"] <= 12 and not d["spicy"] for d in results))

    def test_planner_favorites(self):
        dishes = [self.db.get_dish(18), self.db.get_dish(23)]
        totals, advice = planner_totals(dishes)
        self.assertEqual(totals["price"], 24.0)
        self.assertEqual(totals["calories"], 880)
        self.assertEqual(totals["protein"], 52.0)
        self.assertEqual(len(advice), 3)
        self.db.toggle_favorite(18)
        self.assertIn(18, self.db.favorite_ids())


if __name__ == "__main__":
    unittest.main()
