# constants.py
import pygame

# 颜色
COLORS = {
    "bg": (10, 15, 30),
    "bg_light": (20, 25, 45),
    "panel": (15, 20, 38),
    "panel_border": (40, 50, 80),
    "text": (220, 230, 255),
    "text_dim": (120, 140, 180),
    "accent": (80, 160, 255),
    "accent_hover": (100, 180, 255),
    "success": (80, 200, 120),
    "danger": (220, 80, 80),
    "warning": (255, 180, 60),
    "enemy_hp": (200, 80, 80),
    "player_hp": (80, 180, 200),
    "shield": (100, 160, 255),
    "pp": (255, 200, 80),
    "boss": (220, 60, 220),
}

# 字体大小
FONT_SIZES = {
    "title": 48,
    "large": 32,
    "medium": 24,
    "small": 18,
    "tiny": 14,
}

# 界面常量
MAIN_MENU = 0
INTERPRETER_UPGRADE = 1
PLUGIN_MANAGER = 2
PLUGIN_UPGRADE = 3
BATTLE = 4
DOCUMENTATION = 5

# 战斗常量
INITIAL_PP = 10
INITIAL_CAPACITY = 5
INITIAL_LINE_LIMIT = 3
INITIAL_PLAYER_HP = 100
