import os
from pathlib import Path
from kivy.app import App
from kivy.core.window import Window
from kivy.graphics import Color, Rectangle
from kivy.lang import Builder
from kivy.metrics import dp
from kivy.properties import StringProperty
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.checkbox import CheckBox
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.uix.scrollview import ScrollView
from kivy.uix.spinner import Spinner
from kivy.uix.tabbedpanel import TabbedPanel, TabbedPanelItem
from kivy.uix.textinput import TextInput
from kivy.utils import platform

from core import AVOIDS, CATEGORIES, MEAL_TYPES, MealDB, planner_totals, recommend_dishes

if platform in ("win", "linux", "macosx"):
    Window.size = (430, 790)

Builder.load_string("""
<Label>:
    font_name: app.font_name
<Button>:
    font_name: app.font_name
<TextInput>:
    font_name: app.font_name
<Spinner>:
    font_name: app.font_name
""")


def paint(widget, rgba):
    with widget.canvas.before:
        Color(*rgba)
        rect = Rectangle(pos=widget.pos, size=widget.size)
    def sync(instance, *_args):
        rect.pos = instance.pos
        rect.size = instance.size
    widget.bind(pos=sync, size=sync)


def flat_button(text, callback, color=(0.09, 0.42, 0.32, 1), **kwargs):
    return Button(text=text, on_release=callback, background_normal="", background_color=color, color=(1, 1, 1, 1), **kwargs)


class MealMobileApp(App):
    font_name = StringProperty("")

    def build(self):
        candidates = [
            "/system/fonts/NotoSansCJK-Regular.ttc",
            "/system/fonts/DroidSansFallbackFull.ttf",
            r"C:\Windows\Fonts\msyh.ttc",
            "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
        ]
        self.font_name = next((path for path in candidates if os.path.exists(path)), "")
        data_dir = Path(self.user_data_dir)
        data_dir.mkdir(parents=True, exist_ok=True)
        self.db = MealDB(data_dir / "meal_mobile.db")
        self.title = "校园餐食顾问"
        root = BoxLayout(orientation="vertical", spacing=dp(4), padding=(dp(6), dp(6)))
        paint(root, (0.94, 0.97, 0.95, 1))
        header = Label(text="[b]校园餐食顾问[/b]  ·  本地离线版", markup=True, color=(1, 1, 1, 1),
                       size_hint_y=None, height=dp(54), font_size=dp(19))
        paint(header, (0.07, 0.23, 0.19, 1))
        root.add_widget(header)
        self.tabs = TabbedPanel(do_default_tab=False, tab_height=dp(48), tab_pos="top_mid")
        self.tabs.add_widget(self._make_tab("菜品", self._library_view()))
        self.tabs.add_widget(self._make_tab("推荐", self._recommend_view()))
        self.tabs.add_widget(self._make_tab("搭配", self._planner_view()))
        self.tabs.add_widget(self._make_tab("收藏", self._favorite_view()))
        root.add_widget(self.tabs)
        self.refresh_all()
        return root

    def _make_tab(self, title, content):
        tab = TabbedPanelItem(text=title)
        tab.add_widget(content)
        return tab

    def _scroll_grid(self):
        scroll = ScrollView()
        grid = GridLayout(cols=1, spacing=dp(8), padding=dp(8), size_hint_y=None)
        grid.bind(minimum_height=grid.setter("height"))
        scroll.add_widget(grid)
        return scroll, grid

    def _library_view(self):
        page = BoxLayout(orientation="vertical", spacing=dp(6))
        top = BoxLayout(size_hint_y=None, height=dp(48), spacing=dp(6))
        self.search_input = TextInput(hint_text="搜索菜品、食堂或标签", multiline=False)
        top.add_widget(self.search_input)
        top.add_widget(flat_button("搜索", lambda *_: self.refresh_library(), (0.09, 0.42, 0.32, 1)))
        page.add_widget(top)
        second = BoxLayout(size_hint_y=None, height=dp(48), spacing=dp(6))
        self.category_spinner = Spinner(text="全部", values=["全部"] + CATEGORIES)
        second.add_widget(self.category_spinner)
        second.add_widget(flat_button("新增菜品", lambda *_: self.open_dish_popup()))
        page.add_widget(second)
        scroll, self.library_grid = self._scroll_grid()
        page.add_widget(scroll)
        return page

    def _recommend_view(self):
        page = BoxLayout(orientation="vertical", spacing=dp(6), padding=dp(8))
        form = GridLayout(cols=2, spacing=dp(7), size_hint_y=None, height=dp(250))
        form.add_widget(Label(text="用餐时段", color=(0.1, 0.22, 0.2, 1)))
        self.meal_spinner = Spinner(text="午餐", values=["早餐", "午餐", "晚餐", "不限"])
        form.add_widget(self.meal_spinner)
        form.add_widget(Label(text="预算（元）", color=(0.1, 0.22, 0.2, 1)))
        self.budget_input = TextInput(text="20", multiline=False, input_filter="float")
        form.add_widget(self.budget_input)
        form.add_widget(Label(text="营养目标", color=(0.1, 0.22, 0.2, 1)))
        self.goal_spinner = Spinner(text="均衡", values=["减脂", "均衡", "增肌"])
        form.add_widget(self.goal_spinner)
        form.add_widget(Label(text="忌口 / 过敏原", color=(0.1, 0.22, 0.2, 1)))
        self.avoid_spinner = Spinner(text="不忌口", values=["不忌口"] + AVOIDS)
        form.add_widget(self.avoid_spinner)
        checks = BoxLayout(spacing=dp(8))
        self.no_spicy_check = CheckBox(active=False, size_hint_x=None, width=dp(40))
        checks.add_widget(self.no_spicy_check)
        checks.add_widget(Label(text="不要辣"))
        self.veg_check = CheckBox(active=False, size_hint_x=None, width=dp(40))
        checks.add_widget(self.veg_check)
        checks.add_widget(Label(text="只要素食"))
        form.add_widget(checks)
        form.add_widget(Label(text=""))
        page.add_widget(form)
        page.add_widget(flat_button("生成推荐", lambda *_: self.run_recommend()))
        scroll, self.recommend_grid = self._scroll_grid()
        page.add_widget(scroll)
        return page

    def _planner_view(self):
        page = BoxLayout(orientation="vertical", spacing=dp(6), padding=dp(8))
        page.add_widget(Label(text="勾选 1 到 8 道菜，自动计算总价和营养。", size_hint_y=None, height=dp(34)))
        scroll = ScrollView()
        self.plan_grid = GridLayout(cols=1, spacing=dp(4), size_hint_y=None)
        self.plan_grid.bind(minimum_height=self.plan_grid.setter("height"))
        scroll.add_widget(self.plan_grid)
        page.add_widget(scroll)
        page.add_widget(flat_button("计算营养搭配", lambda *_: self.calculate_plan(), size_hint_y=None, height=dp(48)))
        return page

    def _favorite_view(self):
        page = BoxLayout(orientation="vertical")
        scroll, self.favorite_grid = self._scroll_grid()
        page.add_widget(scroll)
        return page

    def _card(self, dish, mode="library"):
        card = BoxLayout(orientation="vertical", size_hint_y=None, height=dp(142),
                         padding=dp(10), spacing=dp(3))
        paint(card, (1, 1, 1, 1))
        title = Label(text=f"[b]{dish['name']}[/b]", markup=True, color=(0.08, 0.22, 0.18, 1),
                      halign="left", size_hint_y=0.28)
        title.bind(size=lambda instance, value: setattr(instance, "text_size", value))
        info = Label(text=f"{dish['canteen']} · {dish['category']} · ¥{dish['price']:.1f} · {dish['calories']} kcal · 蛋白质 {dish['protein']:.0f}g",
                     color=(0.34, 0.43, 0.40, 1), halign="left", size_hint_y=0.24)
        info.bind(size=lambda instance, value: setattr(instance, "text_size", value))
        tags = Label(text=dish["tags"], color=(0.12, 0.45, 0.34, 1), halign="left", size_hint_y=0.2)
        tags.bind(size=lambda instance, value: setattr(instance, "text_size", value))
        actions = BoxLayout(spacing=dp(6), size_hint_y=0.28)
        if mode == "favorite":
            actions.add_widget(flat_button("取消收藏", lambda *_: self.remove_favorite(dish["id"]), (0.63, 0.20, 0.15, 1)))
            actions.add_widget(flat_button("编辑 / 修改价格", lambda *_: self.open_dish_popup(dish["id"])))
        elif mode == "result":
            reason = Label(text=f"匹配分 {dish['score']} · {dish['reason']}", color=(0.55, 0.30, 0.04, 1), halign="left")
            reason.bind(size=lambda instance, value: setattr(instance, "text_size", value))
            actions.add_widget(reason)
        else:
            actions.add_widget(flat_button("收藏", lambda *_: self.toggle_favorite(dish["id"])))
            actions.add_widget(flat_button("编辑 / 修改价格", lambda *_: self.open_dish_popup(dish["id"]), (0.12, 0.35, 0.52, 1)))
        card.add_widget(title)
        card.add_widget(info)
        card.add_widget(tags)
        card.add_widget(actions)
        return card

    def refresh_all(self):
        self.refresh_library()
        self.refresh_planner()
        self.refresh_favorites()

    def refresh_library(self):
        self.library_grid.clear_widgets()
        rows = self.db.list_dishes(self.search_input.text.strip(), self.category_spinner.text)
        for dish in rows:
            self.library_grid.add_widget(self._card(dish, "library"))

    def refresh_favorites(self):
        self.favorite_grid.clear_widgets()
        rows = self.db.favorite_dishes()
        if not rows:
            self.favorite_grid.add_widget(Label(text="还没有收藏菜品", color=(0.4, 0.45, 0.43, 1), size_hint_y=None, height=dp(60)))
        for dish in rows:
            self.favorite_grid.add_widget(self._card(dish, "favorite"))

    def refresh_planner(self):
        self.plan_grid.clear_widgets()
        self.plan_checks = []
        for dish in self.db.list_dishes():
            row = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(5))
            check = CheckBox(size_hint_x=None, width=dp(42))
            row.add_widget(check)
            label = Label(text=f"{dish['name']} · ¥{dish['price']:.1f} · {dish['calories']} kcal · 蛋白质 {dish['protein']:.0f}g",
                          halign="left", valign="middle", color=(0.1, 0.22, 0.2, 1))
            label.bind(size=lambda instance, value: setattr(instance, "text_size", value))
            row.add_widget(label)
            self.plan_grid.add_widget(row)
            self.plan_checks.append((check, dish))

    def toggle_favorite(self, dish_id):
        self.db.toggle_favorite(dish_id)
        self.refresh_favorites()

    def remove_favorite(self, dish_id):
        self.db.toggle_favorite(dish_id)
        self.refresh_favorites()

    def toggle_check_row(self, parent_check, *_args):
        try:
            row = next(instance for instance in self.root.children[0].children if hasattr(instance, "children") and parent_check in instance.children)
            for child in row.children:
                if isinstance(child, CheckBox) and child is not parent_check:
                    child.active = parent_check.active
        except Exception:
            pass

    def message(self, title, text):
        content = BoxLayout(orientation="vertical", padding=dp(12), spacing=dp(10))
        label = Label(text=text, halign="center", valign="middle")
        label.bind(size=lambda instance, value: setattr(instance, "text_size", value))
        content.add_widget(label)
        content.add_widget(flat_button("确定", lambda *_args: popup.dismiss(), size_hint_y=None, height=dp(44)))
        popup = Popup(title=title, content=content, size_hint=(0.88, 0.55))
        popup.open()

    def open_dish_popup(self, dish_id=None):
        dish = self.db.get_dish(dish_id) if dish_id else {
            "name": "", "canteen": "第一食堂", "category": "主食", "meal_type": "午餐",
            "price": 10.0, "calories": 500, "protein": 20.0, "fat": 15.0,
            "carbs": 70.0, "spicy": 0, "tags": "", "rating": 4.5,
        }
        content = BoxLayout(orientation="vertical", padding=dp(8), spacing=dp(7))
        scroll = ScrollView()
        form = GridLayout(cols=2, spacing=dp(7), size_hint_y=None)
        form.bind(minimum_height=form.setter("height"))
        fields = {}
        def add_text(label, key):
            form.add_widget(Label(text=label, color=(0.1, 0.22, 0.2, 1)))
            widget = TextInput(text=str(dish.get(key, "")), multiline=False)
            fields[key] = widget
            form.add_widget(widget)
        add_text("菜品名称 *", "name")
        add_text("食堂 *", "canteen")
        form.add_widget(Label(text="分类", color=(0.1, 0.22, 0.2, 1)))
        category = Spinner(text=dish["category"], values=CATEGORIES)
        form.add_widget(category)
        form.add_widget(Label(text="适用时段", color=(0.1, 0.22, 0.2, 1)))
        meal = Spinner(text=dish["meal_type"], values=MEAL_TYPES)
        form.add_widget(meal)
        for label, key, hint in [
            ("价格（元）*", "price", "float"), ("热量（kcal）*", "calories", "int"),
            ("蛋白质（g）*", "protein", "float"), ("脂肪（g）*", "fat", "float"),
            ("碳水（g）*", "carbs", "float"), ("评分（0-5）", "rating", "float"),
        ]:
            form.add_widget(Label(text=label, color=(0.1, 0.22, 0.2, 1)))
            widget = TextInput(text=str(dish.get(key, "")), multiline=False, input_filter=hint)
            fields[key] = widget
            form.add_widget(widget)
        form.add_widget(Label(text="辛辣", color=(0.1, 0.22, 0.2, 1)))
        spicy = CheckBox(active=bool(dish.get("spicy")), size_hint_x=None, width=dp(42))
        form.add_widget(spicy)
        add_text("标签（逗号分隔）", "tags")
        scroll.add_widget(form)
        content.add_widget(scroll)

        def save_dish(*_args):
            try:
                data = {
                    "name": fields["name"].text.strip(), "canteen": fields["canteen"].text.strip(),
                    "category": category.text, "meal_type": meal.text,
                    "price": float(fields["price"].text), "calories": int(float(fields["calories"].text)),
                    "protein": float(fields["protein"].text), "fat": float(fields["fat"].text),
                    "carbs": float(fields["carbs"].text), "rating": float(fields["rating"].text),
                    "spicy": spicy.active, "tags": fields["tags"].text.strip(),
                }
            except ValueError:
                self.message("输入错误", "价格、热量、营养和评分必须是数字")
                return
            if not data["name"] or not data["canteen"]:
                self.message("输入错误", "菜品名称和食堂不能为空")
                return
            if data["price"] < 0 or data["calories"] < 0 or min(data["protein"], data["fat"], data["carbs"]) < 0:
                self.message("输入错误", "价格和营养数据不能为负数")
                return
            if not 0 <= data["rating"] <= 5:
                self.message("输入错误", "评分必须在 0 到 5 之间")
                return
            self.db.save_dish(data, dish_id)
            popup.dismiss()
            self.refresh_all()

        buttons = BoxLayout(size_hint_y=None, height=dp(48), spacing=dp(7))
        buttons.add_widget(flat_button("保存", save_dish))
        if dish_id:
            def delete_dish(*_args):
                confirm_content = BoxLayout(orientation="vertical", padding=dp(12), spacing=dp(10))
                confirm_content.add_widget(Label(text="确定删除这个菜品吗？"))
                row = BoxLayout(spacing=dp(8))
                confirm = Popup(title="确认删除", content=confirm_content, size_hint=(0.82, 0.34))
                def do_delete(*_args2):
                    self.db.delete_dish(dish_id)
                    confirm.dismiss()
                    popup.dismiss()
                    self.refresh_all()
                row.add_widget(flat_button("确定删除", do_delete, (0.63, 0.20, 0.15, 1)))
                row.add_widget(flat_button("取消", lambda *_args2: confirm.dismiss()))
                confirm_content.add_widget(row)
                confirm.open()
            buttons.add_widget(flat_button("删除", delete_dish, (0.63, 0.20, 0.15, 1)))
        buttons.add_widget(flat_button("取消", lambda *_args: popup.dismiss(), (0.42, 0.48, 0.46, 1)))
        content.add_widget(buttons)
        popup = Popup(title="编辑菜品" if dish_id else "新增菜品", content=content,
                      size_hint=(0.94, 0.9), auto_dismiss=False)
        popup.open()

    def run_recommend(self):
        try:
            budget = float(self.budget_input.text)
        except ValueError:
            self.message("预算错误", "预算必须是数字")
            return
        avoided = [] if self.avoid_spinner.text == "不忌口" else [self.avoid_spinner.text]
        results = recommend_dishes(
            self.db.list_dishes(), self.meal_spinner.text, budget, self.goal_spinner.text,
            self.no_spicy_check.active, self.veg_check.active, avoided,
        )
        self.recommend_grid.clear_widgets()
        if not results:
            self.recommend_grid.add_widget(Label(text="没有符合条件的菜品", size_hint_y=None, height=dp(60)))
        for index, dish in enumerate(results, 1):
            card = self._card(dish, "result")
            self.recommend_grid.add_widget(card)

    def calculate_plan(self):
        selected = [dish for check, dish in self.plan_checks if check.active]
        if not selected:
            self.message("提示", "请至少选择一道菜")
            return
        if len(selected) > 8:
            self.message("选择过多", "一次最多计算 8 道菜")
            return
        totals, advice = planner_totals(selected)
        lines = ["已选菜品："]
        lines += [f"· {dish['name']}  ¥{dish['price']:.1f}  {dish['calories']} kcal" for dish in selected]
        lines += [
            "", f"总价格：¥{totals['price']:.2f}", f"总热量：{totals['calories']} kcal",
            f"蛋白质：{totals['protein']:.0f} g", f"脂肪：{totals['fat']:.0f} g",
            f"碳水：{totals['carbs']:.0f} g", "", "营养建议：",
        ]
        lines += [f"· {item}" for item in advice]
        self.message("营养搭配结果", "\n".join(lines))


if __name__ == "__main__":
    MealMobileApp().run()
