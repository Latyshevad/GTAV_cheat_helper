import csv
import ctypes
import json
import queue
import shutil
import sys
import threading
import time
import tkinter as tk
import webbrowser
from pathlib import Path
from ctypes import wintypes
from tkinter import messagebox, ttk

import pystray
from PIL import Image
from pynput import keyboard

APP_DIR = Path(sys.executable).resolve().parent if getattr(sys, "frozen", False) else Path(__file__).resolve().parent
RESOURCE_DIR = Path(getattr(sys, "_MEIPASS", APP_DIR))
CONFIG_PATH = APP_DIR / "config.json"
CSV_PATH = APP_DIR / "cheats.csv"
DEFAULT_CONFIG = {
    "game_window_title": "Grand Theft Auto V",
    "window_width_ratio": 0.60,
    "window_height_ratio": 0.45,
    "opacity": 0.85,
    "language": "ru",
}
HEADERS = ["Name", "text cheat", "phonenumber"]
LANGUAGE_OPTIONS = {"Русский": "ru", "English": "en"}
TEXTS = {
    "ru": {
        "app_title": "GTA V Cheat Helper",
        "tray_settings": "Настройки", "tray_exit": "Выйти",
        "panel_title": "GTA V  /  ЧИТЫ", "panel_hide_hint": "НАЖМИТЕ ~ ДЛЯ СКРЫТИЯ",
        "settings_title": "GTA V Cheat Helper — Настройки",
        "tab_settings": "Настройки", "tab_cheats": "Читы", "tab_about": "О авторе",
        "about_heading": "Привет! Меня зовут Андрей.",
        "about_text": "В свободное время я создаю удобные приложения, которые делают повседневные задачи проще.\n\nБуду рад вашей поддержке! Подписывайтесь на мой GitHub, а если приложение вам понравилось — можете поддержать меня звёздами в Telegram. Спасибо!",
        "github_button": "Мой GitHub", "telegram_button": "Поддержать звёздами",
        "label_game_title": "Заголовок окна GTA V",
        "label_width": "Ширина панели (доля от окна, 0.05–1)",
        "label_height": "Высота панели (доля от окна, 0.05–1)",
        "label_opacity": "Непрозрачность (0.1–1)", "label_language": "Язык приложения",
        "save": "Сохранить", "cheat_name": "Описание", "cheat_text": "Текст чита",
        "phone_number": "Телефон", "add": "Добавить", "delete": "Удалить",
        "error_title": "Ошибка", "empty_game_title": "Укажите заголовок окна GTA V.",
        "invalid_settings": "Размеры должны быть от 0.05 до 1, непрозрачность — от 0.1 до 1.",
        "save_error_title": "Ошибка сохранения",
    },
    "en": {
        "app_title": "GTA V Cheat Helper",
        "tray_settings": "Settings", "tray_exit": "Exit",
        "panel_title": "GTA V  /  CHEATS", "panel_hide_hint": "PRESS ~ TO HIDE",
        "settings_title": "GTA V Cheat Helper — Settings",
        "tab_settings": "Settings", "tab_cheats": "Cheats", "tab_about": "About",
        "about_heading": "Hi! I'm Andrey.",
        "about_text": "In my free time, I create handy apps that make everyday tasks a little easier.\n\nI'd love your support! Follow me on GitHub, and if you enjoy this app, you can support me with Telegram Stars. Thank you!",
        "github_button": "My GitHub", "telegram_button": "Support with Telegram Stars",
        "label_game_title": "GTA V window title",
        "label_width": "Panel width (window ratio, 0.05–1)",
        "label_height": "Panel height (window ratio, 0.05–1)",
        "label_opacity": "Opacity (0.1–1)", "label_language": "Application language",
        "save": "Save", "cheat_name": "Name", "cheat_text": "Cheat text",
        "phone_number": "Phone number", "add": "Add", "delete": "Delete",
        "error_title": "Error", "empty_game_title": "Enter the GTA V window title.",
        "invalid_settings": "Panel dimensions must be from 0.05 to 1, and opacity from 0.1 to 1.",
        "save_error_title": "Save error",
    },
}
CHEAT_NAMES_EN = {
    "Бессмертие (5 минут)": "Invincibility (5 minutes)",
    "Максимум здоровья и брони": "Max Health and Armor",
    "Повысить уровень розыска на 1 звезду": "Raise Wanted Level by 1 Star",
    "Понизить уровень розыска на 1 звезду": "Lower Wanted Level by 1 Star",
    "Взрывная атака в ближнем бою": "Explosive Melee",
    "Пьяный режим": "Drunk Mode",
    "Быстрый бег": "Fast Run",
    "Быстрое плавание": "Fast Swim",
    "Суперпрыжок": "Super Jump",
    "Восстановить шкалу спецспособностей": "Recharge Special Ability",
    "Падение с неба": "Skyfall",
    "Прицеливание в замедленном времени": "Slow Motion Aim",
    "Взрыв в небе и чёрный смартфон": "Explosive Phone",
    "Зажигательные патроны": "Flaming Bullets",
    "Взрывные патроны": "Explosive Bullets",
    "Оружие": "Weapons",
    "Лимузин": "Limousine",
    "Спорткар Comet": "Comet Sports Car",
    "Спорткар Rapid GT": "Rapid GT Sports Car",
    "Гольф-кар Caddy": "Caddy Golf Cart",
    "Парашют": "Parachute",
    "Спортивный мотоцикл PCJ600": "PCJ-600 Motorcycle",
    "Кроссовый мотоцикл": "Dirt Bike",
    "Велосипед BMX": "BMX Bike",
    "Самолёт Duster": "Duster Plane",
    "Самолёт Stunt Plane": "Stunt Plane",
    "Вертолёт Buzzard": "Buzzard Helicopter",
    "Мусоровоз Trashmaster": "Trashmaster Garbage Truck",
    "Бронированный автомобиль Duke O’Death": "Duke O'Death",
    "Субмарина Kraken": "Kraken Submarine",
    "Гидроплан Dodo": "Dodo Seaplane",
    "Автомобиль Go Go Monkey Blista": "Go Go Monkey Blista",
    "Смена погоды": "Change Weather",
    "Лунная гравитация": "Moon Gravity",
    "Скользящие машины": "Slippery Cars",
}
CHEAT_NAMES_RU = {english: russian for russian, english in CHEAT_NAMES_EN.items()}

user32 = ctypes.windll.user32 if sys.platform == "win32" else None
VK_OEM_3, VK_RETURN, VK_ESCAPE = 0xC0, 0x0D, 0x1B

if user32 is not None:
    user32.GetForegroundWindow.restype = wintypes.HWND
    user32.GetParent.restype = wintypes.HWND
    user32.IsWindow.argtypes = [wintypes.HWND]
    user32.IsWindow.restype = wintypes.BOOL
    user32.GetWindowTextLengthW.argtypes = [wintypes.HWND]
    user32.GetWindowTextLengthW.restype = ctypes.c_int
    user32.GetWindowTextW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
    user32.IsWindowVisible.argtypes = [wintypes.HWND]
    user32.IsWindowVisible.restype = wintypes.BOOL
    user32.GetClientRect.argtypes = [wintypes.HWND, ctypes.c_void_p]
    user32.GetClientRect.restype = wintypes.BOOL
    user32.ClientToScreen.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.POINT)]
    user32.ClientToScreen.restype = wintypes.BOOL
    user32.SetForegroundWindow.argtypes = [wintypes.HWND]
    user32.SetForegroundWindow.restype = wintypes.BOOL
    user32.SetWindowPos.argtypes = [wintypes.HWND, wintypes.HWND, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, wintypes.UINT]
    user32.SetWindowPos.restype = wintypes.BOOL


def load_config():
    if not CONFIG_PATH.exists():
        packaged_config = RESOURCE_DIR / "config.json"
        if packaged_config != CONFIG_PATH and packaged_config.is_file():
            shutil.copyfile(packaged_config, CONFIG_PATH)
        else:
            CONFIG_PATH.write_text(json.dumps(DEFAULT_CONFIG, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            return DEFAULT_CONFIG.copy()
    try:
        raw = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
        if not isinstance(raw, dict):
            raw = {}
    except (OSError, ValueError):
        raw = {}
    result = DEFAULT_CONFIG.copy()
    title = raw.get("game_window_title")
    if isinstance(title, str) and title.strip():
        result["game_window_title"] = title.strip()
    for key in ("window_width_ratio", "window_height_ratio"):
        value = raw.get(key)
        if isinstance(value, (int, float)) and 0.05 <= value <= 1:
            result[key] = float(value)
    value = raw.get("opacity")
    if isinstance(value, (int, float)) and 0.1 <= value <= 1:
        result["opacity"] = float(value)
    language = raw.get("language")
    if isinstance(language, str) and language.lower() in TEXTS:
        result["language"] = language.lower()
    return result


def load_cheat_rows():
    if not CSV_PATH.exists():
        packaged_csv = RESOURCE_DIR / "cheats.csv"
        if packaged_csv != CSV_PATH and packaged_csv.is_file():
            shutil.copyfile(packaged_csv, CSV_PATH)
        else:
            with CSV_PATH.open("w", encoding="utf-8-sig", newline="") as f:
                csv.writer(f).writerow(HEADERS)
            return []
    items = []
    try:
        with CSV_PATH.open("r", encoding="utf-8-sig", newline="") as f:
            header = next(f, "").rstrip("\r\n")
            if next(csv.reader([header], strict=True), None) != HEADERS:
                return []
            for line in f:
                try:
                    row = next(csv.reader([line], strict=True), [])
                    if len(row) == 3:
                        items.append(tuple(cell.strip() for cell in row))
                except csv.Error:
                    continue
    except (OSError, csv.Error, UnicodeError):
        pass
    return items


def find_game_window(title):
    found = []
    wanted = title.casefold()
    callback_type = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)

    def visit(hwnd, _):
        if user32.IsWindowVisible(hwnd):
            length = user32.GetWindowTextLengthW(hwnd)
            if length:
                buf = ctypes.create_unicode_buffer(length + 1)
                user32.GetWindowTextW(hwnd, buf, length + 1)
                if wanted in buf.value.casefold():
                    found.append(hwnd)
                    return False
        return True

    user32.EnumWindows(callback_type(visit), 0)
    return found[0] if found else None


def client_bounds(hwnd):
    class RECT(ctypes.Structure):
        _fields_ = [("left", ctypes.c_long), ("top", ctypes.c_long), ("right", ctypes.c_long), ("bottom", ctypes.c_long)]
    rect = RECT()
    if not user32.GetClientRect(hwnd, ctypes.byref(rect)):
        return None
    point = wintypes.POINT(0, 0)
    user32.ClientToScreen(hwnd, ctypes.byref(point))
    return point.x, point.y, rect.right, rect.bottom


class CheatHelper:
    def __init__(self):
        self.config = load_config()
        self.cheat_rows = load_cheat_rows()
        self.cheats = [(name, code) for name, code, _phone in self.cheat_rows if code]
        self.events = queue.Queue()
        self.pressed = set()
        self.controller = keyboard.Controller()
        self.game_hwnd = None
        self.menu_open = False
        self.panel_enabled = False
        self.running = True
        self.settings_window = None
        self.root = tk.Tk()
        self.root.withdraw()
        self.root.title(self._t("app_title"))
        self.root.configure(bg="#111813")
        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)
        self.root.attributes("-alpha", self.config["opacity"])
        self._build_panel()
        self._install_noactivate()
        self.listener = keyboard.Listener(on_press=self._on_key_press, on_release=self._on_key_release)
        self.listener.start()
        self.tray = pystray.Icon(
            "gta-v-cheat-helper",
            self._make_icon(),
            self._t("app_title"),
            menu=self._make_tray_menu(),
        )
        threading.Thread(target=self.tray.run, daemon=True).start()
        self.root.after(70, self._tick)

    def _t(self, key):
        return TEXTS[self.config["language"]][key]

    def _make_tray_menu(self):
        return pystray.Menu(
            pystray.MenuItem(self._t("tray_settings"), self._settings_from_tray),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem(self._t("tray_exit"), self._exit_from_tray),
        )

    def _apply_language(self):
        self.root.title(self._t("app_title"))
        self.panel_title_label.configure(text=self._t("panel_title"))
        self.panel_hint_label.configure(text=self._t("panel_hide_hint"))
        self._populate_cheat_buttons()
        if hasattr(self, "tray"):
            self.tray.title = self._t("app_title")
            self.tray.menu = self._make_tray_menu()
            self.tray.update_menu()
        if self.settings_window and self.settings_window.winfo_exists():
            self._populate_settings_window(self.settings_window)

    def _build_panel(self):
        outer = tk.Frame(self.root, bg="#111813", highlightbackground="#64d968", highlightthickness=2)
        outer.pack(fill="both", expand=True)
        header = tk.Frame(outer, bg="#17241a")
        header.pack(fill="x")
        self.panel_title_label = tk.Label(header, text=self._t("panel_title"), fg="#8bea70", bg="#17241a", font=("Segoe UI", 11, "bold"), padx=12, pady=8)
        self.panel_title_label.pack(side="left")
        self.panel_hint_label = tk.Label(header, text=self._t("panel_hide_hint"), fg="#879489", bg="#17241a", font=("Segoe UI", 8), padx=10)
        self.panel_hint_label.pack(side="right")
        body = tk.Frame(outer, bg="#111813")
        body.pack(fill="both", expand=True, padx=8, pady=8)
        canvas = tk.Canvas(body, bg="#111813", highlightthickness=0, borderwidth=0)
        self.canvas = canvas
        scrollbar = ttk.Scrollbar(body, orient="vertical", command=canvas.yview)
        grid = tk.Frame(canvas, bg="#111813")
        grid.bind("<Configure>", lambda _e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=grid, anchor="nw", tags="grid")
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        canvas.bind("<Configure>", lambda e: canvas.itemconfigure("grid", width=e.width))
        canvas.bind_all("<MouseWheel>", self._on_mousewheel)
        canvas.bind_all("<Button-4>", self._on_mousewheel)
        canvas.bind_all("<Button-5>", self._on_mousewheel)
        self.cheat_grid = grid
        for col in range(2):
            grid.grid_columnconfigure(col, weight=1, uniform="cheat")
        self._populate_cheat_buttons()

    def _populate_cheat_buttons(self):
        for child in self.cheat_grid.winfo_children():
            child.destroy()
        for index, (name, code) in enumerate(self.cheats):
            display_name = CHEAT_NAMES_EN.get(name, name) if self.config["language"] == "en" else name
            button = tk.Button(self.cheat_grid, text=f"{code}\n{display_name}", command=lambda value=code: self._type_code(value),
                               bg="#1d2c20", fg="#dbf2d4", activebackground="#365a3b", activeforeground="white",
                               relief="flat", font=("Segoe UI", 10, "bold"), padx=8, pady=8, cursor="hand2",
                               justify="center")
            button.grid(row=index // 2, column=index % 2, sticky="ew", padx=4, pady=4)

    def _settings_from_tray(self, _icon=None, _item=None):
        self.events.put("settings")

    def _show_settings(self):
        if self.settings_window and self.settings_window.winfo_exists():
            self.settings_window.deiconify()
            self.settings_window.lift()
            return

        window = tk.Toplevel(self.root)
        self.settings_window = window
        window.title(self._t("settings_title"))
        window.geometry("720x500")
        window.minsize(620, 420)
        window.configure(bg="#111813")
        try:
            window.iconbitmap(str(RESOURCE_DIR / "icon.ico"))
        except tk.TclError:
            pass
        window.protocol("WM_DELETE_WINDOW", self._close_settings)

        self._populate_settings_window(window)

    def _populate_settings_window(self, window):
        window.title(self._t("settings_title"))
        for child in window.winfo_children():
            child.destroy()

        style = ttk.Style(window)
        style.configure("TNotebook", background="#111813", borderwidth=0)
        style.configure("TNotebook.Tab", padding=(14, 8))
        notebook = ttk.Notebook(window)
        notebook.pack(fill="both", expand=True, padx=12, pady=12)

        settings_tab = tk.Frame(notebook, bg="#111813")
        cheats_tab = tk.Frame(notebook, bg="#111813")
        about_tab = tk.Frame(notebook, bg="#111813")
        notebook.add(settings_tab, text=self._t("tab_settings"))
        notebook.add(cheats_tab, text=self._t("tab_cheats"))
        notebook.add(about_tab, text=self._t("tab_about"))

        self._build_settings_tab(settings_tab)
        self._build_cheats_tab(cheats_tab)
        about_card = tk.Frame(about_tab, bg="#111813")
        about_card.pack(expand=True, padx=36, pady=28)
        tk.Label(about_card, text=self._t("about_heading"),
                 bg="#111813", fg="#8bea70", font=("Segoe UI", 16, "bold")).pack(pady=(0, 14))
        tk.Label(
            about_card,
            text=self._t("about_text"),
            bg="#111813", fg="#c8d6ca", font=("Segoe UI", 11),
            justify="center", wraplength=520,
        ).pack(pady=(0, 22))
        links = tk.Frame(about_card, bg="#111813")
        links.pack()
        tk.Button(
            links, text=self._t("github_button"), command=lambda: webbrowser.open("https://github.com/Latyshevad"),
            bg="#1d2c20", fg="#dbf2d4", activebackground="#365a3b", activeforeground="white",
            relief="flat", font=("Segoe UI", 10, "bold"), padx=18, pady=9, cursor="hand2",
        ).pack(side="left", padx=6)
        tk.Button(
            links, text=self._t("telegram_button"), command=lambda: webbrowser.open("https://t.me/Dreas_dev"),
            bg="#1d2c20", fg="#dbf2d4", activebackground="#365a3b", activeforeground="white",
            relief="flat", font=("Segoe UI", 10, "bold"), padx=18, pady=9, cursor="hand2",
        ).pack(side="left", padx=6)

    def _close_settings(self):
        if self.settings_window and self.settings_window.winfo_exists():
            self.settings_window.destroy()
        self.settings_window = None

    def _build_settings_tab(self, parent):
        form = tk.Frame(parent, bg="#111813")
        form.pack(fill="both", expand=True, padx=24, pady=20)
        fields = [
            (self._t("label_game_title"), "game_window_title"),
            (self._t("label_width"), "window_width_ratio"),
            (self._t("label_height"), "window_height_ratio"),
            (self._t("label_opacity"), "opacity"),
        ]
        self.settings_vars = {}
        for row, (label, key) in enumerate(fields):
            tk.Label(form, text=label, bg="#111813", fg="#c8d6ca", font=("Segoe UI", 10)).grid(
                row=row, column=0, sticky="w", padx=(0, 16), pady=10
            )
            variable = tk.StringVar(value=str(self.config[key]))
            self.settings_vars[key] = variable
            ttk.Entry(form, textvariable=variable, width=36).grid(row=row, column=1, sticky="ew", pady=10)
        language_row = len(fields)
        tk.Label(form, text=self._t("label_language"), bg="#111813", fg="#c8d6ca", font=("Segoe UI", 10)).grid(
            row=language_row, column=0, sticky="w", padx=(0, 16), pady=10
        )
        language_var = tk.StringVar(value="English" if self.config["language"] == "en" else "Русский")
        self.settings_vars["language"] = language_var
        ttk.Combobox(form, textvariable=language_var, values=tuple(LANGUAGE_OPTIONS), state="readonly", width=33).grid(
            row=language_row, column=1, sticky="ew", pady=10
        )
        form.grid_columnconfigure(1, weight=1)
        ttk.Button(form, text=self._t("save"), command=self._save_settings).grid(
            row=language_row + 1, column=1, sticky="e", pady=(24, 0)
        )

    def _save_settings(self):
        values = {key: variable.get().strip() for key, variable in self.settings_vars.items()}
        if not values["game_window_title"]:
            messagebox.showerror(self._t("error_title"), self._t("empty_game_title"), parent=self.settings_window)
            return
        try:
            width = float(values["window_width_ratio"])
            height = float(values["window_height_ratio"])
            opacity = float(values["opacity"])
            if not (0.05 <= width <= 1 and 0.05 <= height <= 1 and 0.1 <= opacity <= 1):
                raise ValueError
        except ValueError:
            messagebox.showerror(self._t("error_title"), self._t("invalid_settings"), parent=self.settings_window)
            return
        new_config = {
            "game_window_title": values["game_window_title"],
            "window_width_ratio": width,
            "window_height_ratio": height,
            "opacity": opacity,
            "language": LANGUAGE_OPTIONS.get(values["language"], "ru"),
        }
        try:
            CONFIG_PATH.write_text(json.dumps(new_config, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            self.config = new_config
            self.root.attributes("-alpha", opacity)
            self._apply_language()
        except OSError as error:
            messagebox.showerror(self._t("save_error_title"), str(error), parent=self.settings_window)

    def _build_cheats_tab(self, parent):
        area = tk.Frame(parent, bg="#111813")
        area.pack(fill="both", expand=True, padx=12, pady=12)
        columns = ("name", "text cheat", "phonenumber")
        tree = ttk.Treeview(area, columns=columns, show="headings", selectmode="browse")
        self.cheats_tree = tree
        headings = (self._t("cheat_name"), self._t("cheat_text"), self._t("phone_number"))
        for column, title, width in zip(columns, headings, (230, 160, 170)):
            tree.heading(column, text=title)
            tree.column(column, width=width, minwidth=100, stretch=True)
        scroll = ttk.Scrollbar(area, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scroll.set)
        tree.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")
        for row in self.cheat_rows:
            tree.insert("", "end", values=self._localized_cheat_row(row))
        tree.bind("<Double-1>", self._edit_cheat_cell)

        buttons = tk.Frame(parent, bg="#111813")
        buttons.pack(fill="x", padx=12, pady=(0, 12))
        ttk.Button(buttons, text=self._t("add"), command=self._add_cheat_row).pack(side="left")
        ttk.Button(buttons, text=self._t("delete"), command=self._delete_cheat_row).pack(side="left", padx=8)
        ttk.Button(buttons, text=self._t("save"), command=self._save_cheats).pack(side="right")

    def _localized_cheat_row(self, row):
        name, code, phone = row
        if self.config["language"] == "en":
            name = CHEAT_NAMES_EN.get(name, name)
        return name, code, phone

    def _edit_cheat_cell(self, event):
        tree = self.cheats_tree
        row_id = tree.identify_row(event.y)
        column_id = tree.identify_column(event.x)
        if not row_id or not column_id:
            return
        column_index = int(column_id[1:]) - 1
        box = tree.bbox(row_id, column_id)
        if not box:
            return
        x, y, width, height = box
        values = list(tree.item(row_id, "values"))
        editor = ttk.Entry(tree)
        editor.insert(0, values[column_index])
        editor.place(x=x, y=y, width=width, height=height)
        editor.focus_set()

        def finish(_event=None):
            if not editor.winfo_exists():
                return
            values[column_index] = editor.get().strip()
            tree.item(row_id, values=values)
            editor.destroy()

        editor.bind("<Return>", finish)
        editor.bind("<FocusOut>", finish)

    def _add_cheat_row(self):
        row_id = self.cheats_tree.insert("", "end", values=("", "", ""))
        self.cheats_tree.selection_set(row_id)
        self.cheats_tree.see(row_id)

    def _delete_cheat_row(self):
        for row_id in self.cheats_tree.selection():
            self.cheats_tree.delete(row_id)

    def _save_cheats(self):
        rows = []
        for row_id in self.cheats_tree.get_children():
            row = tuple(str(value).strip() for value in self.cheats_tree.item(row_id, "values"))
            if self.config["language"] == "en":
                row = (CHEAT_NAMES_RU.get(row[0], row[0]), row[1], row[2])
            rows.append(row)
        try:
            with CSV_PATH.open("w", encoding="utf-8-sig", newline="") as file:
                writer = csv.writer(file)
                writer.writerow(HEADERS)
                writer.writerows(rows)
        except OSError as error:
            messagebox.showerror(self._t("save_error_title"), str(error), parent=self.settings_window)
            return
        self.cheat_rows = rows
        self.cheats = [(name, code) for name, code, _phone in rows if code]
        self._populate_cheat_buttons()

    def _on_mousewheel(self, event):
        if event.widget.winfo_toplevel() != self.root:
            return
        if getattr(event, "num", None) == 4:
            amount = -1
        elif getattr(event, "num", None) == 5:
            amount = 1
        else:
            amount = -1 if event.delta > 0 else 1
        self.canvas.yview_scroll(amount, "units")
        return "break"

    def _install_noactivate(self):
        self.root.update_idletasks()
        hwnd = ctypes.windll.user32.GetParent(self.root.winfo_id())
        GWL_EXSTYLE = -20
        WS_EX_NOACTIVATE, WS_EX_TOOLWINDOW = 0x08000000, 0x00000080
        style = user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
        user32.SetWindowLongW(hwnd, GWL_EXSTYLE, style | WS_EX_NOACTIVATE | WS_EX_TOOLWINDOW)
        self.overlay_hwnd = hwnd

    def _make_icon(self):
        image = Image.open(RESOURCE_DIR / "icon.png").convert("RGBA")
        image.load()
        return image

    def _key_vk(self, key):
        vk = getattr(key, "vk", None)
        if vk is None and hasattr(key, "value"):
            vk = getattr(key.value, "vk", None)
        return vk

    def _on_key_press(self, key):
        vk = self._key_vk(key)
        if vk not in (VK_OEM_3, VK_RETURN, VK_ESCAPE) or vk in self.pressed:
            return
        self.pressed.add(vk)
        self.events.put(vk)

    def _on_key_release(self, key):
        self.pressed.discard(self._key_vk(key))
    def _type_code(self, code):
        hwnd = self.game_hwnd
        if not hwnd or not user32.IsWindow(hwnd):
            return
        try:
            user32.SetForegroundWindow(hwnd)
            time.sleep(0.08)
            for character in code:
                self.controller.type(character)
                time.sleep(0.045)
        except Exception:
            pass
        self.panel_enabled = True

    def _position_panel(self, bounds):
        x, y, game_w, game_h = bounds
        width = max(1, int(game_w * self.config["window_width_ratio"]))
        height = max(1, int(game_h * self.config["window_height_ratio"]))
        self.root.geometry(f"{width}x{height}+{x + (game_w - width)//2}+{y + game_h - height}")

    def _tick(self):
        if not self.running:
            return
        while True:
            try:
                vk = self.events.get_nowait()
            except queue.Empty:
                break
            if vk == "settings":
                self._show_settings()
                continue
            if vk == "exit":
                self._shutdown()
                return
            active = self.game_hwnd and user32.GetForegroundWindow() == self.game_hwnd
            if active and vk == VK_OEM_3:
                self.menu_open = not self.menu_open
                self.panel_enabled = not self.panel_enabled
            elif active and vk in (VK_RETURN, VK_ESCAPE):
                self.menu_open = False
                self.panel_enabled = False
        hwnd = find_game_window(self.config["game_window_title"])
        self.game_hwnd = hwnd
        if hwnd:
            bounds = client_bounds(hwnd)
            foreground = user32.GetForegroundWindow() == hwnd
            show = foreground and self.menu_open and self.panel_enabled and bounds is not None
            if show:
                self._position_panel(bounds)
                if not self.root.winfo_viewable():
                    self.root.deiconify()
                user32.SetWindowPos(self.overlay_hwnd, -1, 0, 0, 0, 0, 0x0001 | 0x0002 | 0x0010)
            else:
                if self.root.winfo_viewable():
                    self.root.withdraw()
        else:
            self.menu_open = False
            self.panel_enabled = False
            if self.root.winfo_viewable():
                self.root.withdraw()
        self.root.after(70, self._tick)

    def _exit_from_tray(self, _icon=None, _item=None):
        self.events.put("exit")

    def _shutdown(self):
        if not self.running:
            return
        self.running = False
        try:
            self.listener.stop()
            self.tray.stop()
        except Exception:
            pass
        self.root.destroy()

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    if sys.platform != "win32":
        raise SystemExit("GTA V Cheat Helper поддерживает только Windows.")
    CheatHelper().run()



