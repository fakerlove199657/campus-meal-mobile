from __future__ import annotations

import sqlite3
from pathlib import Path

CATEGORIES = ["早餐", "主食", "荤菜", "素菜", "汤粥", "轻食"]
MEAL_TYPES = ["早餐", "午餐", "晚餐", "通用"]
AVOIDS = ["辛辣", "含花生", "含奶制品", "含大豆", "含虾"]

DISHES = [
    ("鲜肉包与豆浆", "第一食堂", "早餐", "早餐", 4.5, 420, 17, 14, 58, 0, "经典早餐,含大豆", 4.5),
    ("小米粥鸡蛋套餐", "第一食堂", "早餐", "早餐", 5.0, 330, 16, 9, 48, 0, "清淡,低脂", 4.6),
    ("全麦鸡胸三明治", "第二食堂", "轻食", "早餐", 9.8, 410, 28, 11, 50, 0, "高蛋白,低脂,轻食", 4.7),
    ("豆浆油条套餐", "第一食堂", "早餐", "早餐", 4.0, 520, 11, 27, 60, 0, "含大豆", 4.2),
    ("燕麦牛奶水果杯", "风味餐厅", "轻食", "早餐", 7.5, 360, 14, 8, 59, 0, "含奶制品,素食,低脂", 4.6),
    ("牛肉汤面", "第二食堂", "主食", "早餐", 10.0, 560, 25, 16, 78, 0, "高蛋白", 4.6),
    ("番茄炒蛋盖饭", "第一食堂", "主食", "午餐", 10.0, 620, 22, 24, 82, 0, "家常", 4.5),
    ("宫保鸡丁饭", "第二食堂", "荤菜", "午餐", 13.0, 720, 34, 24, 88, 1, "高蛋白,辛辣,含花生", 4.7),
    ("黑椒牛柳饭", "风味餐厅", "荤菜", "午餐", 16.0, 760, 38, 27, 92, 0, "高蛋白", 4.8),
    ("清蒸鱼套餐", "第二食堂", "荤菜", "午餐", 17.0, 580, 42, 14, 62, 0, "高蛋白,清淡", 4.7),
    ("香菇滑鸡饭", "第一食堂", "主食", "午餐", 14.0, 650, 31, 18, 88, 0, "家常", 4.6),
    ("麻婆豆腐饭", "第二食堂", "素菜", "午餐", 9.5, 610, 19, 24, 83, 1, "辛辣,含大豆", 4.4),
    ("鸡胸藜麦轻食碗", "风味餐厅", "轻食", "午餐", 16.8, 480, 38, 12, 54, 0, "高蛋白,低脂,轻食", 4.8),
    ("菌菇青菜素面", "第一食堂", "主食", "午餐", 8.5, 450, 14, 8, 79, 0, "素食,清淡,低脂", 4.5),
    ("香辣牛肉拌面", "风味餐厅", "主食", "午餐", 15.0, 730, 32, 25, 94, 1, "辛辣,高蛋白", 4.6),
    ("虾仁滑蛋饭", "第二食堂", "主食", "午餐", 16.0, 640, 36, 21, 73, 0, "高蛋白,含虾", 4.7),
    ("冬瓜排骨汤套餐", "第一食堂", "汤粥", "晚餐", 15.0, 560, 29, 20, 66, 0, "清淡", 4.6),
    ("西兰花鸡胸餐", "第二食堂", "轻食", "晚餐", 15.5, 450, 36, 11, 48, 0, "高蛋白,低脂,轻食,含蔬菜", 4.8),
    ("酸菜鱼米饭", "风味餐厅", "荤菜", "晚餐", 18.0, 690, 37, 22, 81, 1, "微辣,高蛋白", 4.6),
    ("红烧茄子盖饭", "第一食堂", "素菜", "晚餐", 9.0, 680, 14, 30, 92, 0, "素食,含大豆", 4.3),
    ("三鲜水饺", "第二食堂", "主食", "晚餐", 11.0, 590, 24, 18, 78, 0, "含虾,高蛋白", 4.6),
    ("牛肉砂锅", "风味餐厅", "荤菜", "晚餐", 17.0, 660, 35, 21, 79, 0, "高蛋白", 4.7),
    ("紫菜蛋花汤杂粮饭", "第一食堂", "汤粥", "晚餐", 8.5, 430, 16, 10, 67, 0, "清淡,低脂,含蔬菜", 4.5),
    ("照烧鸡腿饭", "第二食堂", "主食", "晚餐", 15.0, 740, 32, 27, 90, 0, "含大豆", 4.6),
]


class MealDB:
    def __init__(self, path, seed=True):
        self.path = Path(path)
        conn = self._connect()
        try:
            conn.executescript("""
            CREATE TABLE IF NOT EXISTS dishes(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL, canteen TEXT NOT NULL, category TEXT NOT NULL,
                meal_type TEXT NOT NULL, price REAL NOT NULL, calories INTEGER NOT NULL,
                protein REAL NOT NULL, fat REAL NOT NULL, carbs REAL NOT NULL,
                spicy INTEGER NOT NULL DEFAULT 0, tags TEXT NOT NULL DEFAULT '',
                rating REAL NOT NULL DEFAULT 4.5
            );
            CREATE TABLE IF NOT EXISTS favorites(
                dish_id INTEGER PRIMARY KEY,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(dish_id) REFERENCES dishes(id) ON DELETE CASCADE
            );
            """)
            if seed and not conn.execute("SELECT COUNT(*) FROM dishes").fetchone()[0]:
                conn.executemany("""
                    INSERT INTO dishes(name,canteen,category,meal_type,price,calories,
                    protein,fat,carbs,spicy,tags,rating)
                    VALUES(?,?,?,?,?,?,?,?,?,?,?,?)
                """, DISHES)
            conn.commit()
        finally:
            conn.close()

    def _connect(self):
        conn = sqlite3.connect(self.path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys=ON")
        return conn

    def list_dishes(self, q="", category=""):
        conn = self._connect()
        try:
            sql = "SELECT * FROM dishes WHERE 1=1"
            params = []
            if q:
                sql += " AND (name LIKE ? OR canteen LIKE ? OR tags LIKE ?)"
                key = f"%{q}%"
                params += [key, key, key]
            if category and category != "全部":
                sql += " AND category=?"
                params.append(category)
            sql += " ORDER BY rating DESC, id"
            return [dict(row) for row in conn.execute(sql, params).fetchall()]
        finally:
            conn.close()

    def get_dish(self, dish_id):
        conn = self._connect()
        try:
            row = conn.execute("SELECT * FROM dishes WHERE id=?", (dish_id,)).fetchone()
            return dict(row) if row else None
        finally:
            conn.close()

    def save_dish(self, data, dish_id=None):
        values = (
            data["name"], data["canteen"], data["category"], data["meal_type"],
            data["price"], data["calories"], data["protein"], data["fat"],
            data["carbs"], int(data["spicy"]), data["tags"], data["rating"],
        )
        conn = self._connect()
        try:
            if dish_id:
                conn.execute("""UPDATE dishes SET name=?,canteen=?,category=?,meal_type=?,
                    price=?,calories=?,protein=?,fat=?,carbs=?,spicy=?,tags=?,rating=?
                    WHERE id=?""", values + (dish_id,))
                result_id = dish_id
            else:
                cursor = conn.execute("""INSERT INTO dishes(name,canteen,category,meal_type,
                    price,calories,protein,fat,carbs,spicy,tags,rating)
                    VALUES(?,?,?,?,?,?,?,?,?,?,?,?)""", values)
                result_id = cursor.lastrowid
            conn.commit()
            return result_id
        finally:
            conn.close()

    def delete_dish(self, dish_id):
        conn = self._connect()
        try:
            conn.execute("DELETE FROM dishes WHERE id=?", (dish_id,))
            conn.commit()
        finally:
            conn.close()

    def favorite_ids(self):
        conn = self._connect()
        try:
            return {row[0] for row in conn.execute("SELECT dish_id FROM favorites")}
        finally:
            conn.close()

    def favorite_dishes(self):
        conn = self._connect()
        try:
            rows = conn.execute("""SELECT d.* FROM favorites f JOIN dishes d ON d.id=f.dish_id
                                   ORDER BY f.created_at DESC""").fetchall()
            return [dict(row) for row in rows]
        finally:
            conn.close()

    def toggle_favorite(self, dish_id):
        conn = self._connect()
        try:
            found = conn.execute("SELECT 1 FROM favorites WHERE dish_id=?", (dish_id,)).fetchone()
            if found:
                conn.execute("DELETE FROM favorites WHERE dish_id=?", (dish_id,))
                active = False
            else:
                conn.execute("INSERT INTO favorites(dish_id) VALUES(?)", (dish_id,))
                active = True
            conn.commit()
            return active
        finally:
            conn.close()


def recommend_dishes(dishes, meal_type, budget, goal, no_spicy=False, vegetarian=False, avoided=None):
    avoided = set(avoided or [])
    results = []
    for original in dishes:
        dish = dict(original)
        tags = set(dish["tags"].split(","))
        if meal_type != "不限" and dish["meal_type"] not in (meal_type, "通用"):
            continue
        if dish["price"] > budget or (no_spicy and dish["spicy"]):
            continue
        if vegetarian and "素食" not in tags:
            continue
        if avoided & tags:
            continue
        if goal == "减脂":
            score = dish["protein"] * 3 - dish["fat"] * 1.5 - dish["calories"] * 0.06 + dish["rating"] * 2
        elif goal == "增肌":
            score = dish["protein"] * 4 + dish["carbs"] * 0.4 - dish["fat"] * 0.8 + dish["rating"] * 1.5
        else:
            score = dish["rating"] * 5 + dish["protein"] * 1.5 - abs(dish["calories"] - 600) * 0.03 - abs(dish["price"] - budget * 0.7) * 0.4
        reasons = []
        if dish["protein"] >= 25:
            reasons.append("蛋白质充足")
        if dish["calories"] <= 500:
            reasons.append("热量较低")
        if dish["price"] <= budget * 0.6:
            reasons.append("价格实惠")
        if dish["rating"] >= 4.7:
            reasons.append("评分较高")
        dish["score"] = round(score, 2)
        dish["reason"] = "、".join(reasons[:3] or ["营养与价格较均衡"])
        results.append(dish)
    return sorted(results, key=lambda item: (-item["score"], item["price"], item["id"]))[:3]


def planner_totals(dishes):
    totals = {
        "price": sum(d["price"] for d in dishes),
        "calories": sum(d["calories"] for d in dishes),
        "protein": sum(d["protein"] for d in dishes),
        "fat": sum(d["fat"] for d in dishes),
        "carbs": sum(d["carbs"] for d in dishes),
    }
    advice = []
    if totals["calories"] < 500:
        advice.append("总热量偏低，如果是一顿正餐可以补充主食。")
    elif totals["calories"] > 900:
        advice.append("总热量偏高，建议减少高脂菜品。")
    else:
        advice.append("总热量处于常见正餐的合理范围。")
    advice.append("蛋白质充足，适合作为正餐。" if totals["protein"] >= 25 else "蛋白质略少，可增加蛋、肉或豆制品。")
    has_veg = any("含蔬菜" in d["tags"] or d["category"] == "素菜" for d in dishes)
    advice.append("搭配中包含蔬菜。" if has_veg else "建议增加一份蔬菜，使营养更均衡。")
    return totals, advice
