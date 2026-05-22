# ui.py
import math
import os
import random
import sys

import pygame
from constants import (
    BATTLE,
    COLORS,
    DOCUMENTATION,
    FONT_SIZES,
    INTERPRETER_UPGRADE,
    MAIN_MENU,
    PLUGIN_MANAGER,
    PLUGIN_UPGRADE,
)


def resource_path(relative_path):
    """获取资源的绝对路径"""
    try:
        # 打包后的exe会有一个 _MEIPASS 属性
        base_path = sys._MEIPASS
    except AttributeError:
        # 开发环境使用当前目录
        base_path = os.path.abspath(".")

    return os.path.join(base_path, relative_path)


class UI:
    def __init__(
        self,
        screen,
        width,
        height,
        state,
        plugin_upgrade,
        plugin_manager,
        interpreter_upgrade,
        battle_system,
    ):
        self.screen = screen
        self.width = width
        self.height = height
        self.state = state
        self.plugin_upgrade = plugin_upgrade
        self.plugin_manager = plugin_manager
        self.interpreter_upgrade = interpreter_upgrade
        self.battle = battle_system

        self.current_screen = MAIN_MENU
        self.selected_plugin_id = None
        self.selected_upgrade_plugin = "damage"

        # 字体缓存
        self.fonts = {}
        for name, size in FONT_SIZES.items():
            self.fonts[name] = pygame.font.Font(resource_path("font.ttf"), size)

        # 按钮区域
        self.buttons = []
        self.back_button = None
        self.upgrade_buttons = []
        self.plugin_buttons = []
        self.plugin_selector_buttons = []

        # 输入框
        self.input_text = ""
        self.input_active = True

        # 代码雨背景
        self.code_rain = []
        self.init_code_rain()

        # 文档内容
        self.doc_content = self.get_detailed_documentation()
        self.doc_scroll = 0

        # 图标缓存
        self.interpreter_icon = self.create_interpreter_icon(200, 200)

        # 战斗相关
        self.exec_button = None
        self.doc_button = None
        self.battle_log_scroll = 0

        # 通知系统
        self.notification = ""
        self.notification_timer = 0

        # 左侧菜单宽度
        self.menu_width = 260

    def show_notification(self, msg, duration=90):
        self.notification = msg
        self.notification_timer = duration

    def get_font(self, name):
        return self.fonts.get(name, self.fonts["small"])

    def init_code_rain(self):
        for i in range(80):
            self.code_rain.append(
                {
                    "x": random.randint(0, self.width),
                    "y": random.randint(0, self.height),
                    "char": random.choice(
                        [
                            "0",
                            "1",
                            "d",
                            "a",
                            "m",
                            "g",
                            "e",
                            "(",
                            ")",
                            "{",
                            "}",
                            ";",
                            "=",
                            "+",
                            "-",
                        ]
                    ),
                    "speed": random.randint(1, 4),
                }
            )

    def update_code_rain(self):
        for drop in self.code_rain:
            drop["y"] += drop["speed"]
            if drop["y"] > self.height:
                drop["y"] = 0
                drop["x"] = random.randint(0, self.width)

    def draw_code_rain(self):
        font = self.get_font("tiny")
        for drop in self.code_rain:
            alpha = max(20, 80 - int(drop["y"] / self.height * 80))
            text = font.render(drop["char"], True, COLORS["accent"])
            text.set_alpha(alpha)
            self.screen.blit(text, (drop["x"], drop["y"]))

    def create_interpreter_icon(self, w, h):
        surface = pygame.Surface((w, h), pygame.SRCALPHA)
        cx, cy = w // 2, h // 2
        r = min(w, h) // 3
        pygame.draw.rect(
            surface,
            COLORS["accent"],
            (10, 10, w - 20, h - 20),
            border_radius=20,
            width=3,
        )
        pygame.draw.circle(surface, COLORS["accent"], (cx, cy), r, width=2)
        pygame.draw.circle(surface, COLORS["accent"], (cx, cy), r // 4)
        for angle in range(0, 360, 45):
            rad = angle * 3.14159 / 180
            x = cx + r * 1.2 * math.cos(rad)
            y = cy + r * 1.2 * math.sin(rad)
            pygame.draw.line(surface, COLORS["accent"], (cx, cy), (x, y), 2)
        return surface

    def create_plugin_icon(self, plugin_id, size=40):
        surface = pygame.Surface((size, size), pygame.SRCALPHA)
        color = COLORS["accent"]
        center = size // 2

        if plugin_id == "damage":
            pygame.draw.line(surface, color, (10, size - 10), (center, 10), 3)
            pygame.draw.line(surface, color, (center, 10), (size - 10, size - 10), 3)
        elif plugin_id == "damage_all":
            for i in range(3):
                x = 10 + i * 10
                pygame.draw.line(surface, color, (x, size - 10), (center, 10), 2)
        elif plugin_id == "execute":
            pygame.draw.rect(surface, color, (center - 5, 10, 10, size - 20))
            pygame.draw.polygon(
                surface, color, [(center - 12, 10), (center + 12, 10), (center, 25)]
            )
        elif plugin_id == "poison":
            pygame.draw.circle(surface, color, (center, center), 12)
            pygame.draw.circle(surface, (80, 200, 80), (center, center), 8)
        elif plugin_id == "broken_bomb":
            pygame.draw.circle(surface, color, (center, center), 14)
            pygame.draw.line(
                surface,
                (255, 100, 100),
                (center - 8, center - 8),
                (center + 8, center + 8),
                3,
            )
            pygame.draw.line(
                surface,
                (255, 100, 100),
                (center + 8, center - 8),
                (center - 8, center + 8),
                3,
            )
        elif plugin_id == "shield":
            points = [
                (center, 8),
                (size - 8, 20),
                (size - 8, size - 12),
                (center, size - 8),
                (8, size - 12),
                (8, 20),
            ]
            pygame.draw.polygon(surface, color, points, 2)
        elif plugin_id == "counter":
            pygame.draw.arc(
                surface, color, pygame.Rect(10, 10, size - 20, size - 20), 0, 3.14, 3
            )
            pygame.draw.line(surface, color, (center, center), (size - 10, 10), 2)
        elif plugin_id == "heal":
            pygame.draw.circle(surface, color, (center, center), 12)
            pygame.draw.line(
                surface, color, (center, center - 8), (center, center + 8), 2
            )
            pygame.draw.line(
                surface, color, (center - 8, center), (center + 8, center), 2
            )
        elif plugin_id == "regen":
            pygame.draw.rect(surface, color, (center - 4, 8, 8, size - 16))
            pygame.draw.circle(surface, color, (center, 6), 6)
            for i in range(3):
                y = 15 + i * 10
                pygame.draw.line(surface, color, (center - 6, y), (center + 6, y), 1)
        else:
            pygame.draw.rect(surface, color, (10, 10, size - 20, size - 20), 2)

        return surface

    def get_detailed_documentation(self):
        return [
            "═══════════════════════════════════════════════════════════",
            "                        指令文档                         ",
            "═══════════════════════════════════════════════════════════",
            "",
            "攻击类指令",
            "─────────────────────────────────────────────────────────",
            "damage(idx, val)     单体攻击",
            "  - idx: 敌人索引 (0 ~ 当前敌人数-1)",
            "  - val: 基础伤害值 (受伤害上限、暴击、真伤影响)",
            "  - 示例: damage(0, 25)",
            "",
            "damage_all(val)      群体攻击",
            "  - val: 基础伤害值 (受群攻衰减影响)",
            "  - 示例: damage_all(15)",
            "",
            "execute(idx, threshold%)  斩杀",
            "  - idx: 敌人索引",
            "  - threshold: 斩杀线百分比 (15%~30%)",
            "  - 示例: execute(0, 20)",
            "",
            "poison(idx, turns)   中毒",
            "  - idx: 敌人索引",
            "  - turns: 中毒持续回合数",
            "  - 每回合敌人行动前自动扣血",
            "  - 示例: poison(0, 3)",
            "",
            "broken_bomb()        损坏炸药",
            "  - 本回合不能使用其他指令",
            "  - 下一回合自动引爆",
            "",
            "  引爆概率公示:",
            "  ┌─────────────────────────────────────────────────────┐",
            "  │ 升级前 (无安全性校准):                               │",
            "  │   ├── 20% 敌方全体死亡                               │",
            "  │   ├── 30% 敌方随机一人死亡，另一人半血               │",
            "  │   ├── 30% 无事发生                                   │",
            "  │   └── 20% 我方血量变为1 (自爆)                       │",
            "  ├─────────────────────────────────────────────────────┤",
            "  │ 升级后 (炸药安全性校准, 20PP):                       │",
            "  │   ├── 20% 敌方全体死亡                               │",
            "  │   ├── 40% 敌方随机一人死亡，另一人半血               │",
            "  │   ├── 40% 无事发生                                   │",
            "  │   └── 0%  自爆 (已删除)                              │",
            "  └─────────────────────────────────────────────────────┘",
            "  - 示例: broken_bomb()",
            "",
            "防御类指令",
            "─────────────────────────────────────────────────────────",
            "shield(val)          护盾",
            "  - val: 护盾值 (受护盾上限影响)",
            "  - 护盾可持续多个回合",
            "  - 示例: shield(20)",
            "",
            "counter(val)         反击姿态",
            "  - val: 反击伤害值",
            "  - 本回合受到攻击时自动反击",
            "  - 示例: counter(15)",
            "",
            "辅助类指令",
            "─────────────────────────────────────────────────────────",
            "heal(val)            治疗",
            "  - val: 治疗量 (受治疗上限影响)",
            "  - 示例: heal(12)",
            "",
            "regen(val)           自愈",
            "  - val: 每回合恢复量",
            "  - 持续多个回合",
            "  - 示例: regen(5)",
            "",
            "═══════════════════════════════════════════════════════════",
            "                           其他指令                         ",
            "═══════════════════════════════════════════════════════════",
            "",
            "  可用变量 (自动获取游戏状态)",
            "  ─────────────────────────────────────────────────────────",
            "  player.hp         - 玩家当前血量",
            "  player.max_hp     - 玩家最大血量",
            "  player.shield     - 玩家当前护盾值",
            "  enemies_count     - 剩余敌人数",
            "  enemies[i].hp     - 第i个敌人血量 (i从0开始)",
            "  enemies[i].max_hp - 第i个敌人最大血量",
            "  enemies[i].shield - 第i个敌人护盾值",
            "  enemies[i].type   - 敌人类型 ('boss'/'mage'/'crawler')",
            "  enemies[i].is_boss- 是否为BOSS (True/False)",
            "",
            "  控制流 (if/else/elif)",
            "  ─────────────────────────────────────────────────────────",
            "  if player.hp < 30:",
            "      heal(15)",
            "  elif enemies[0].is_boss:",
            "      damage(0, 25)",
            "  else:",
            "      damage_all(10)",
            "",
            "  内置函数",
            "  ─────────────────────────────────────────────────────────",
            "  len(list)    - 返回列表长度，如 len(enemies)",
            "  range(n)     - 生成0到n-1的序列，用于for循环",
            "  min(a, b)    - 返回最小值",
            "  max(a, b)    - 返回最大值",
            "  sum(list)    - 返回列表所有元素之和",
            "  print(msg)   - 输出调试信息到战斗日志",
            "",
            "  提示: 条件指令、注释、空行不计入行数",
            "",
            "═══════════════════════════════════════════════════════════",
            "                          敌人图鉴                        ",
            "═══════════════════════════════════════════════════════════",
            "",
            "虚空爬虫",
            "─────────────────────────────────────────────────────────",
            "  HP: 50         攻击力: 6-12",
            "  护盾: 无       出现波次: 1-6波",
            "  特性: 基础敌人，数量多但血量低",
            "",
            "虚空法师",
            "─────────────────────────────────────────────────────────",
            "  HP: 60-80     攻击力: 8-18",
            "  护盾: 0-5     出现波次: 4波以后",
            "  特性: 拥有护盾，需要真伤或多次攻击",
            "  特殊技能: 毒雾 (20%概率)",
            "     - 对玩家施毒，持续2回合",
            "     - 中毒伤害 = min(15, 3 + 波次 // 5)",
            "     - 波次5: 4点, 波次10: 5点, 波次20: 7点...",
            "     - 毒伤不受任何减伤效果影响",
            "",
            "虚空护盾使",
            "─────────────────────────────────────────────────────────",
            "  HP: 80     攻击力: 10-18",
            "  护盾: 5     出现波次: 7波以后",
            "  特性: 拥有护盾，且每回合恢复5点",
            "  特殊机制: 伤害溢出回退",
            "     - 当攻击后敌人为负数时，敌人执行伤害溢出回退",
            "     - 回退后血量 = -回退前血量" "",
            "═══════════════════════════════════════════════════════════",
            "                          BOSS图鉴                        ",
            "═══════════════════════════════════════════════════════════",
            "",
            "虚空领主 (每10波出现)",
            "─────────────────────────────────────────────────────────",
            "  HP: 150       攻击力: 15-25",
            "  护盾: 10      出现波次: 10, 20, 30...",
            "",
            "  BOSS机制:",
            "  1. 每回合护盾自动恢复5点",
            "  2. 血量低于30%时攻击力翻倍",
            "  3. 免疫中毒效果",
            "  4. 被斩杀时触发复仇: 对玩家造成50伤害",
            "",
            "  应对策略:",
            "  - 使用真伤绕过护盾",
            "  - 斩杀需谨慎，注意复仇伤害",
            "  - 保持高血量，准备治疗",
            "",
            "═══════════════════════════════════════════════════════════",
            "                      快捷键说明                         ",
            "═══════════════════════════════════════════════════════════",
            "",
            "  ESC  : 退出游戏",
            "  Shift+Enter: 换行（战斗中）",
            "  Enter: 提交代码（战斗中）",
            "  Back : 返回上一级菜单",
            "  滚轮 : 滚动文档页面",
            "",
            "═══════════════════════════════════════════════════════════",
        ]

    def draw_left_panel(self):
        if self.current_screen in [BATTLE, DOCUMENTATION]:
            return

        pygame.draw.rect(
            self.screen, COLORS["panel"], (0, 0, self.menu_width, self.height)
        )
        pygame.draw.line(
            self.screen,
            COLORS["panel_border"],
            (self.menu_width, 0),
            (self.menu_width, self.height),
            2,
        )

        title = self.get_font("title").render("CODE", True, COLORS["accent"])
        self.screen.blit(title, (50, 60))
        title2 = self.get_font("large").render("DUEL", True, COLORS["text"])
        self.screen.blit(title2, (60, 110))

        pp_text = self.get_font("medium").render(
            f"PP: {self.state.pp}", True, COLORS["pp"]
        )
        self.screen.blit(pp_text, (50, 180))

        self.buttons = []
        btn_y = 250
        btn_h = 50
        btn_w = self.menu_width - 80

        btn1_rect = pygame.Rect(40, btn_y, btn_w, btn_h)
        color1 = (
            COLORS["accent_hover"]
            if self.current_screen == BATTLE
            else COLORS["accent"]
        )
        pygame.draw.rect(self.screen, color1, btn1_rect, border_radius=10)
        txt1 = self.get_font("medium").render("开始战斗", True, COLORS["text"])
        self.screen.blit(
            txt1,
            (
                btn1_rect.x + btn1_rect.w // 2 - txt1.get_width() // 2,
                btn1_rect.y + btn1_rect.h // 2 - txt1.get_height() // 2,
            ),
        )
        self.buttons.append(("battle", btn1_rect))

        btn2_rect = pygame.Rect(40, btn_y + 70, btn_w, btn_h)
        color2 = (
            COLORS["accent_hover"]
            if self.current_screen == INTERPRETER_UPGRADE
            else COLORS["accent"]
        )
        pygame.draw.rect(self.screen, color2, btn2_rect, border_radius=10)
        txt2 = self.get_font("medium").render("管理解释器", True, COLORS["text"])
        self.screen.blit(
            txt2,
            (
                btn2_rect.x + btn2_rect.w // 2 - txt2.get_width() // 2,
                btn2_rect.y + btn2_rect.h // 2 - txt2.get_height() // 2,
            ),
        )
        self.buttons.append(("interpreter", btn2_rect))

        btn3_rect = pygame.Rect(40, btn_y + 140, btn_w, btn_h)
        color3 = (
            COLORS["accent_hover"]
            if self.current_screen in [PLUGIN_MANAGER, PLUGIN_UPGRADE]
            else COLORS["accent"]
        )
        pygame.draw.rect(self.screen, color3, btn3_rect, border_radius=10)
        txt3 = self.get_font("medium").render("管理插件", True, COLORS["text"])
        self.screen.blit(
            txt3,
            (
                btn3_rect.x + btn3_rect.w // 2 - txt3.get_width() // 2,
                btn3_rect.y + btn3_rect.h // 2 - txt3.get_height() // 2,
            ),
        )
        self.buttons.append(("plugins", btn3_rect))

        if self.current_screen != MAIN_MENU:
            back_rect = pygame.Rect(40, self.height - 80, btn_w, 50)
            pygame.draw.rect(self.screen, COLORS["danger"], back_rect, border_radius=10)
            back_txt = self.get_font("medium").render("返回", True, COLORS["text"])
            self.screen.blit(
                back_txt,
                (
                    back_rect.x + back_rect.w // 2 - back_txt.get_width() // 2,
                    back_rect.y + back_rect.h // 2 - back_txt.get_height() // 2,
                ),
            )
            self.back_button = back_rect

    def draw_interpreter_upgrade(self):
        right_x = self.menu_width + 20
        right_w = self.width - right_x - 30

        title = self.get_font("large").render("解释器升级", True, COLORS["text"])
        self.screen.blit(title, (right_x, 30))

        icon_x = right_x + (right_w // 2) - 100
        self.screen.blit(self.interpreter_icon, (icon_x, 100))

        upgrades = self.interpreter_upgrade.get_upgrades()
        positions = [
            (right_x + 80, 340),
            (right_x + 380, 340),
            (right_x + 230, 440),
            (right_x + 80, 540),
            (right_x + 380, 540),
        ]

        center_x = icon_x + 100
        center_y = 200
        for pos in positions:
            pygame.draw.line(
                self.screen, COLORS["panel_border"], (center_x, center_y), pos, 2
            )

        self.upgrade_buttons = []
        for i, (up, pos) in enumerate(zip(upgrades, positions)):
            card = pygame.Rect(pos[0] - 85, pos[1] - 45, 170, 90)
            pygame.draw.rect(self.screen, COLORS["bg_light"], card, border_radius=10)
            pygame.draw.rect(
                self.screen, COLORS["panel_border"], card, border_radius=10, width=1
            )

            name = self.get_font("small").render(up["name"], True, COLORS["text"])
            self.screen.blit(name, (pos[0] - 75, pos[1] - 35))

            value_text = f"{up['value']()}{up['unit']}"
            value = self.get_font("medium").render(value_text, True, COLORS["accent"])
            self.screen.blit(value, (pos[0] - 55, pos[1] - 10))

            lvl_text = f"Lv.{up['current_lvl']}/{up['max_lvl']}"
            lvl = self.get_font("tiny").render(lvl_text, True, COLORS["text_dim"])
            self.screen.blit(lvl, (pos[0] - 75, pos[1] + 20))

            cost = up["cost"](up["current_lvl"])
            up_btn = pygame.Rect(pos[0] + 20, pos[1] - 30, 50, 30)
            can_up = self.state.pp >= cost and up["current_lvl"] < up["max_lvl"]
            btn_color = COLORS["success"] if can_up else COLORS["text_dim"]
            pygame.draw.rect(self.screen, btn_color, up_btn, border_radius=5)
            up_text = self.get_font("tiny").render(f"{cost}", True, COLORS["text"])
            self.screen.blit(
                up_text,
                (
                    up_btn.x + up_btn.w // 2 - up_text.get_width() // 2,
                    up_btn.y + up_btn.h // 2 - up_text.get_height() // 2,
                ),
            )

            down_btn = pygame.Rect(pos[0] + 20, pos[1] + 10, 35, 30)
            can_down = up["current_lvl"] > 0
            btn_color2 = COLORS["warning"] if can_down else COLORS["text_dim"]
            pygame.draw.rect(self.screen, btn_color2, down_btn, border_radius=5)
            down_text = self.get_font("tiny").render("-", True, COLORS["text"])
            self.screen.blit(
                down_text,
                (
                    down_btn.x + down_btn.w // 2 - down_text.get_width() // 2,
                    down_btn.y + down_btn.h // 2 - down_text.get_height() // 2,
                ),
            )

            self.upgrade_buttons.append(
                {"id": up["id"], "up_rect": up_btn, "down_rect": down_btn}
            )

    def draw_plugin_manager(self):
        right_x = self.menu_width + 20
        right_w = self.width - right_x - 30

        title = self.get_font("large").render("插件管理", True, COLORS["text"])
        self.screen.blit(title, (right_x, 30))

        used = self.plugin_manager.get_used_capacity()
        max_cap = self.state.get_capacity()
        cap_text = self.get_font("medium").render(
            f"协议容量: {used}/{max_cap}", True, COLORS["pp"]
        )
        self.screen.blit(cap_text, (right_x, 80))

        plugins = self.plugin_manager.get_all_plugins_info()
        cols = 2
        col_w = (right_w - 60) // cols
        start_x = right_x + 20
        start_y = 130
        self.plugin_buttons = []

        for i, plugin in enumerate(plugins):
            row = i // cols
            col = i % cols
            x = start_x + col * col_w
            y = start_y + row * 110
            card = pygame.Rect(x, y, col_w - 20, 100)
            color = COLORS["bg_light"] if plugin["installed"] else COLORS["panel"]
            pygame.draw.rect(self.screen, color, card, border_radius=10)
            pygame.draw.rect(
                self.screen, COLORS["panel_border"], card, border_radius=10, width=1
            )

            icon = self.create_plugin_icon(plugin["id"], 36)
            self.screen.blit(icon, (x + 10, y + 32))

            name = self.get_font("small").render(plugin["name"], True, COLORS["text"])
            self.screen.blit(name, (x + 55, y + 15))

            cap_text2 = self.get_font("tiny").render(
                f"容量: {plugin['capacity']}", True, COLORS["text_dim"]
            )
            self.screen.blit(cap_text2, (x + 55, y + 40))

            if plugin["installed"]:
                btn = pygame.Rect(x + 55, y + 60, 70, 30)
                pygame.draw.rect(self.screen, COLORS["danger"], btn, border_radius=5)
                btn_text = self.get_font("tiny").render("卸载", True, COLORS["text"])
                self.screen.blit(
                    btn_text,
                    (
                        btn.x + btn.w // 2 - btn_text.get_width() // 2,
                        btn.y + btn.h // 2 - btn_text.get_height() // 2,
                    ),
                )
                self.plugin_buttons.append(("uninstall", plugin["id"], btn))
            elif plugin["shopped"] or plugin["default"]:
                btn = pygame.Rect(x + 55, y + 60, 70, 30)
                pygame.draw.rect(self.screen, COLORS["success"], btn, border_radius=5)
                btn_text = self.get_font("tiny").render("安装", True, COLORS["text"])
                self.screen.blit(
                    btn_text,
                    (
                        btn.x + btn.w // 2 - btn_text.get_width() // 2,
                        btn.y + btn.h // 2 - btn_text.get_height() // 2,
                    ),
                )
                self.plugin_buttons.append(("install", plugin["id"], btn))
            else:
                buy_btn = pygame.Rect(x + 55, y + 60, 90, 30)
                can_buy = self.state.pp >= plugin["cost"]
                btn_color = COLORS["success"] if can_buy else COLORS["text_dim"]
                pygame.draw.rect(self.screen, btn_color, buy_btn, border_radius=5)
                btn_text = self.get_font("tiny").render(
                    f"购买({plugin['cost']})", True, COLORS["text"]
                )
                self.screen.blit(
                    btn_text,
                    (
                        buy_btn.x + buy_btn.w // 2 - btn_text.get_width() // 2,
                        buy_btn.y + buy_btn.h // 2 - btn_text.get_height() // 2,
                    ),
                )
                self.plugin_buttons.append(("buy", plugin["id"], buy_btn))

            if plugin["shopped"] or plugin["default"]:
                upgrade_btn = pygame.Rect(x + 55 + 80, y + 60, 50, 30)
                pygame.draw.rect(
                    self.screen, COLORS["accent"], upgrade_btn, border_radius=5
                )
                upgrade_text = self.get_font("tiny").render(
                    "升级", True, COLORS["text"]
                )
                tw2, th2 = upgrade_text.get_size()
                self.screen.blit(
                    upgrade_text,
                    (
                        upgrade_btn.x + upgrade_btn.w // 2 - tw2 // 2,
                        upgrade_btn.y + upgrade_btn.h // 2 - th2 // 2,
                    ),
                )
                self.plugin_buttons.append(("upgrade", plugin["id"], upgrade_btn))

    def draw_plugin_upgrade(self):
        right_x = self.menu_width + 20

        title = self.get_font("large").render("插件升级", True, COLORS["text"])
        self.screen.blit(title, (right_x, 30))

        plugins = [p for p in self.plugin_manager.get_all_plugins_info()]

        self.plugin_selector_buttons = []
        y = 100

        if self.selected_upgrade_plugin:
            upgrades = self.plugin_upgrade.get_all_upgrades(
                self.selected_upgrade_plugin
            )
            x_offset = right_x + 20
            y_offset = 100

            icon_big = self.create_plugin_icon(self.selected_upgrade_plugin, 64)
            self.screen.blit(icon_big, (x_offset, y_offset))

            plugin_info = next(
                (p for p in plugins if p["id"] == self.selected_upgrade_plugin), None
            )
            if plugin_info:
                name_text = self.get_font("medium").render(
                    plugin_info["name"], True, COLORS["text"]
                )
                self.screen.blit(name_text, (x_offset + 80, y_offset + 25))

                cap_text = self.get_font("tiny").render(
                    f"容量: {plugin_info['capacity']}", True, COLORS["text_dim"]
                )
                self.screen.blit(cap_text, (x_offset + 80, y_offset + 50))

            self.upgrade_buttons = []
            y = y_offset + 80
            for up in upgrades:
                if up["max_lvl"] == 0:
                    continue

                card = pygame.Rect(x_offset, y, 420, 55)
                pygame.draw.rect(self.screen, COLORS["bg_light"], card, border_radius=8)

                name = self.get_font("small").render(up["name"], True, COLORS["text"])
                self.screen.blit(name, (x_offset + 15, y + 8))

                value_text = f"{up['current_value']}{up['unit']}"
                value = self.get_font("medium").render(
                    value_text, True, COLORS["accent"]
                )
                self.screen.blit(value, (x_offset + 15, y + 30))

                lvl_text = f"Lv.{up['current_lvl']}/{up['max_lvl']}"
                lvl = self.get_font("tiny").render(lvl_text, True, COLORS["text_dim"])
                self.screen.blit(lvl, (x_offset + 150, y + 35))

                if up["current_lvl"] < up["max_lvl"]:
                    up_btn = pygame.Rect(x_offset + 310, y + 12, 60, 30)
                    can_up = self.state.pp >= up["cost"]
                    btn_color = COLORS["success"] if can_up else COLORS["text_dim"]
                    pygame.draw.rect(self.screen, btn_color, up_btn, border_radius=5)
                    up_text = self.get_font("tiny").render(
                        f"{up['cost']}", True, COLORS["text"]
                    )
                    self.screen.blit(
                        up_text,
                        (
                            up_btn.x + up_btn.w // 2 - up_text.get_width() // 2,
                            up_btn.y + up_btn.h // 2 - up_text.get_height() // 2,
                        ),
                    )
                    self.upgrade_buttons.append(
                        ("up", self.selected_upgrade_plugin, up["id"], up_btn)
                    )

                if up["current_lvl"] > 0:
                    down_btn = pygame.Rect(x_offset + 380, y + 12, 30, 30)
                    pygame.draw.rect(
                        self.screen, COLORS["warning"], down_btn, border_radius=5
                    )
                    down_text = self.get_font("tiny").render("-", True, COLORS["text"])
                    self.screen.blit(
                        down_text,
                        (
                            down_btn.x + down_btn.w // 2 - down_text.get_width() // 2,
                            down_btn.y + down_btn.h // 2 - down_text.get_height() // 2,
                        ),
                    )
                    self.upgrade_buttons.append(
                        ("down", self.selected_upgrade_plugin, up["id"], down_btn)
                    )

                y += 65

    def draw_battle(self):
        content_x = 40
        content_width = self.width - 80

        back_btn = pygame.Rect(20, 20, 80, 40)
        pygame.draw.rect(self.screen, COLORS["danger"], back_btn, border_radius=8)
        back_text = self.get_font("small").render("返回", True, COLORS["text"])
        self.screen.blit(
            back_text,
            (
                back_btn.x + back_btn.w // 2 - back_text.get_width() // 2,
                back_btn.y + back_btn.h // 2 - back_text.get_height() // 2,
            ),
        )
        self.back_button = back_btn

        doc_btn = pygame.Rect(self.width - 100, 20, 80, 40)
        pygame.draw.rect(self.screen, COLORS["accent"], doc_btn, border_radius=8)
        doc_text = self.get_font("small").render("文档", True, COLORS["text"])
        self.screen.blit(
            doc_text,
            (
                doc_btn.x + doc_btn.w // 2 - doc_text.get_width() // 2,
                doc_btn.y + doc_btn.h // 2 - doc_text.get_height() // 2,
            ),
        )
        self.doc_button = doc_btn

        pp_text = self.get_font("medium").render(
            f"PP: {self.state.pp}", True, COLORS["pp"]
        )
        self.screen.blit(pp_text, (self.width - 220, 25))

        code_line_text = self.get_font("medium").render(
            f"代码行数限制: {self.state.get_line_limit()}", True, COLORS["pp"]
        )
        self.screen.blit(code_line_text, (self.width - 220 - 200, 25))

        y_offset = 80
        enemy_count = len(self.state.enemies)
        enemy_width = 200
        total_enemy_width = enemy_count * (enemy_width + 20) - 20
        start_x = content_x + (content_width - total_enemy_width) // 2

        self.enemy_rects = []
        for i, enemy in enumerate(self.state.enemies):
            x = start_x + i * (enemy_width + 20)
            card = pygame.Rect(x, y_offset, enemy_width, 120)
            color = COLORS["boss"] if enemy.get("is_boss") else COLORS["bg_light"]
            pygame.draw.rect(self.screen, color, card, border_radius=10)

            name = self.get_font("medium").render(enemy["name"], True, COLORS["text"])
            self.screen.blit(name, (card.x + 10, card.y + 10))

            hp_pct = enemy["hp"] / enemy["max_hp"]
            pygame.draw.rect(
                self.screen, (60, 20, 20), (card.x + 10, card.y + 45, 180, 12)
            )
            pygame.draw.rect(
                self.screen,
                COLORS["enemy_hp"],
                (card.x + 10, card.y + 45, int(180 * hp_pct), 12),
            )

            hp_text = self.get_font("tiny").render(
                f"{enemy['hp']}/{enemy['max_hp']}", True, COLORS["text"]
            )
            self.screen.blit(hp_text, (card.x + 10, card.y + 62))

            # 护盾
            if enemy.get("shield", 0) > 0:
                shield_text = self.get_font("tiny").render(
                    f"护盾: {enemy['shield']}", True, COLORS["shield"]
                )
            else:
                shield_text = self.get_font("tiny").render(
                    f"护盾: 无", True, COLORS["text_dim"]
                )
            self.screen.blit(shield_text, (card.x + 10, card.y + 80))

            # 中毒
            if enemy.get("poison_turns", 0) > 0:
                poison_text = self.get_font("tiny").render(
                    f"中毒: {enemy['poison_turns']}", True, COLORS["success"]
                )
            else:
                poison_text = self.get_font("tiny").render(
                    f"中毒: 无", True, COLORS["text_dim"]
                )
            self.screen.blit(poison_text, (card.x + 130, card.y + 80))

            self.enemy_rects.append(card)

        player_width = 400
        player_x = content_x + (content_width - player_width) // 2
        player_rect = pygame.Rect(player_x, y_offset + 160, player_width, 80)
        pygame.draw.rect(self.screen, COLORS["bg_light"], player_rect, border_radius=10)

        player_name = self.get_font("medium").render("棱镜核心", True, COLORS["text"])
        self.screen.blit(player_name, (player_rect.x + 15, player_rect.y + 10))

        hp_pct = self.state.player_hp / self.state.player_max_hp
        pygame.draw.rect(
            self.screen, (20, 40, 40), (player_rect.x + 15, player_rect.y + 45, 350, 12)
        )
        pygame.draw.rect(
            self.screen,
            COLORS["player_hp"],
            (player_rect.x + 15, player_rect.y + 45, int(350 * hp_pct), 12),
        )

        hp_text = self.get_font("tiny").render(
            f"{self.state.player_hp}/{self.state.player_max_hp}", True, COLORS["text"]
        )
        self.screen.blit(hp_text, (player_rect.x + 10, player_rect.y + 60))

        # 护盾
        if self.state.player_shield > 0:
            shield_text = self.get_font("tiny").render(
                f"护盾: {self.state.player_shield}", True, COLORS["shield"]
            )
        else:
            shield_text = self.get_font("tiny").render(
                "护盾: 无", True, COLORS["text_dim"]
            )
        self.screen.blit(shield_text, (player_rect.x + 70, player_rect.y + 60))

        # 自愈
        if self.state.player_regen_turns > 0:
            regen_amount = self.plugin_upgrade.get_value("regen", "amount")
            regen_text = self.get_font("tiny").render(
                f"自愈: +{regen_amount} x{self.state.player_regen_turns}",
                True,
                COLORS["success"],
            )
        else:
            regen_text = self.get_font("tiny").render(
                "自愈: 无", True, COLORS["text_dim"]
            )
        self.screen.blit(regen_text, (player_rect.x + 130, player_rect.y + 60))

        # 反击
        if self.state.player_counter_damage > 0:
            counter_text = self.get_font("tiny").render(
                f"反击: {self.state.player_counter_damage}", True, COLORS["warning"]
            )
        else:
            counter_text = self.get_font("tiny").render(
                "反击: 无", True, COLORS["text_dim"]
            )
        self.screen.blit(counter_text, (player_rect.x + 190, player_rect.y + 60))

        # 中毒
        if enemy.get("poison_turns", 0) > 0:
            poison_text = self.get_font("tiny").render(
                f"中毒: {self.state.player_poison_turns}", True, COLORS["success"]
            )
        else:
            poison_text = self.get_font("tiny").render(
                f"中毒: 无", True, COLORS["text_dim"]
            )
        self.screen.blit(poison_text, (player_rect.x + 250, player_rect.y + 60))

        # 炸药状态
        if self.battle.broken_bomb_pending:
            bomb_text = self.get_font("tiny").render(
                "炸药: 待引爆", True, COLORS["danger"]
            )
        else:
            bomb_text = self.get_font("tiny").render(
                "炸药: 无", True, COLORS["text_dim"]
            )
        self.screen.blit(bomb_text, (player_rect.x + 310, player_rect.y + 60))

        # 输入框
        input_width = 800
        input_x = content_x + (content_width - input_width) // 2
        input_rect = pygame.Rect(input_x, y_offset + 280, input_width, 200)
        pygame.draw.rect(self.screen, COLORS["panel"], input_rect, border_radius=10)
        pygame.draw.rect(
            self.screen, COLORS["panel_border"], input_rect, border_radius=10, width=2
        )

        lines = self.input_text.split("\n")
        for i, line in enumerate(lines):
            text = self.get_font("small").render(
                line if line else " ", True, COLORS["text"]
            )
            self.screen.blit(text, (input_rect.x + 10, input_rect.y + 10 + i * 24))

        if self.input_active and pygame.time.get_ticks() % 1000 < 500:
            current_line = len(lines) - 1 if lines else 0
            cursor_x = (
                input_rect.x
                + 10
                + self.get_font("small").size(lines[-1] if lines else "")[0]
            )
            cursor_y = input_rect.y + 10 + current_line * 24
            pygame.draw.line(
                self.screen,
                COLORS["accent"],
                (cursor_x, cursor_y),
                (cursor_x, cursor_y + 20),
                2,
            )

        exec_btn = pygame.Rect(input_x + input_width - 120, y_offset + 500, 100, 45)
        pygame.draw.rect(self.screen, COLORS["success"], exec_btn, border_radius=8)
        exec_text = self.get_font("medium").render("执行", True, COLORS["text"])
        self.screen.blit(
            exec_text,
            (
                exec_btn.x + exec_btn.w // 2 - exec_text.get_width() // 2,
                exec_btn.y + exec_btn.h // 2 - exec_text.get_height() // 2,
            ),
        )
        self.exec_button = exec_btn

        # 日志区域
        log_width = 800
        log_x = content_x + (content_width - log_width) // 2
        log_rect = pygame.Rect(log_x, y_offset + 560, log_width, 120)
        pygame.draw.rect(self.screen, COLORS["panel"], log_rect, border_radius=10)

        # 滚动裁剪
        old_clip = self.screen.get_clip()
        self.screen.set_clip(log_rect)

        # 计算可显示的行数
        line_height = 20
        visible_lines = 120 // line_height
        start_idx = max(0, self.battle_log_scroll // line_height)

        for i, log in enumerate(self.battle.logs):
            if i < start_idx:
                continue
            y = log_rect.y + 10 + (i - start_idx) * line_height
            if y > log_rect.y + log_rect.height - line_height:
                break
            log_text = self.get_font("tiny").render(log, True, COLORS["text_dim"])
            self.screen.blit(log_text, (log_rect.x + 10, y))

        self.screen.set_clip(old_clip)

        # 滚动条
        total_lines = len(self.battle.logs)
        if total_lines * line_height > log_rect.height - 20:
            bar_height = max(
                15,
                log_rect.height * (log_rect.height - 20) // (total_lines * line_height),
            )
            bar_y = log_rect.y + (
                self.battle_log_scroll
                / (total_lines * line_height - log_rect.height + 20)
            ) * (log_rect.height - bar_height)
            pygame.draw.rect(
                self.screen,
                COLORS["accent"],
                (log_rect.x + log_rect.width - 8, bar_y, 4, bar_height),
                border_radius=2,
            )

    def draw_documentation(self):
        right_x = 20
        right_w = self.width - right_x - 30

        title = self.get_font("large").render("指令文档", True, COLORS["text"])
        self.screen.blit(title, (right_x, 30))

        scroll_area = pygame.Rect(right_x, 80, right_w, self.height - 150)
        line_height = 24
        total_height = len(self.doc_content) * line_height
        max_scroll = max(0, total_height - (self.height - 150))
        self.doc_scroll = max(0, min(self.doc_scroll, max_scroll))

        old_clip = self.screen.get_clip()
        self.screen.set_clip(scroll_area)

        y = 80 - self.doc_scroll
        for line in self.doc_content:
            if line.startswith("═══"):
                color = COLORS["accent"]
            elif line.startswith(" "):
                color = COLORS["text"]
            else:
                color = COLORS["text_dim"]
            text = self.get_font("small").render(line, True, color)
            self.screen.blit(text, (right_x, y))
            y += line_height

        self.screen.set_clip(old_clip)

        if total_height > (self.height - 150):
            bar_height = max(
                50, (self.height - 150) * (self.height - 150) // total_height
            )
            bar_y = 80 + (self.doc_scroll / max_scroll) * (
                (self.height - 150) - bar_height
            )
            pygame.draw.rect(
                self.screen,
                COLORS["accent"],
                (self.width - 15, bar_y, 5, bar_height),
                border_radius=3,
            )

        back_btn = pygame.Rect(right_x, self.height - 60, 100, 40)
        pygame.draw.rect(self.screen, COLORS["accent"], back_btn, border_radius=8)
        back_text = self.get_font("medium").render("返回", True, COLORS["text"])
        self.screen.blit(
            back_text,
            (
                back_btn.x + back_btn.w // 2 - back_text.get_width() // 2,
                back_btn.y + back_btn.h // 2 - back_text.get_height() // 2,
            ),
        )
        self.back_button = back_btn

    def draw(self):
        self.screen.fill(COLORS["bg"])

        self.update_code_rain()
        self.draw_code_rain()

        self.draw_left_panel()

        if self.current_screen == MAIN_MENU:
            if self.state.last_battle_result:
                if self.state.last_battle_result == "win":
                    self.show_notification(
                        f"你赢了! 获得 {self.state.get_pp_reward()} PP!"
                    )
                else:
                    self.show_notification(
                        f"你输了... 扣除 {self.state.last_battle_result.split('lose|')[1]} PP."
                    )
                self.state.last_battle_result = None

            title = self.get_font("title").render("CODE DUEL", True, COLORS["accent"])
            self.screen.blit(
                title,
                (self.width // 2 - title.get_width() // 2, self.height // 2 - 100),
            )
            subtitle = self.get_font("medium").render(
                "点击左侧按钮开始", True, COLORS["text_dim"]
            )
            self.screen.blit(
                subtitle,
                (self.width // 2 - subtitle.get_width() // 2, self.height // 2),
            )
        elif self.current_screen == INTERPRETER_UPGRADE:
            self.draw_interpreter_upgrade()
        elif self.current_screen == PLUGIN_MANAGER:
            self.draw_plugin_manager()
        elif self.current_screen == PLUGIN_UPGRADE:
            self.draw_plugin_upgrade()
        elif self.current_screen == BATTLE:
            self.draw_battle()
        elif self.current_screen == DOCUMENTATION:
            self.draw_documentation()

        if self.notification_timer > 0 and self.notification:
            self.notification_timer -= 1

            # 提示背景
            font = self.get_font("medium")
            text_surf = font.render(self.notification, True, COLORS["text"])
            text_rect = text_surf.get_rect(center=(self.width // 2, self.height - 80))

            # 背景框
            padding = 20
            bg_rect = pygame.Rect(
                0, 0, text_rect.width + padding * 2, text_rect.height + padding
            )
            bg_rect.center = (self.width // 2, self.height - 80)
            pygame.draw.rect(self.screen, (0, 0, 0, 200), bg_rect, border_radius=10)
            pygame.draw.rect(
                self.screen, COLORS["accent"], bg_rect, border_radius=10, width=2
            )

            self.screen.blit(text_surf, text_rect)

        pygame.display.flip()

    def handle_click(self, pos):
        if self.back_button and self.back_button.collidepoint(pos):
            if self.current_screen == PLUGIN_UPGRADE:
                self.current_screen = PLUGIN_MANAGER
            elif self.current_screen == DOCUMENTATION:
                self.current_screen = BATTLE
            else:
                self.current_screen = MAIN_MENU
            return True

        if (
            hasattr(self, "doc_button")
            and self.doc_button
            and self.doc_button.collidepoint(pos)
        ):
            if self.current_screen == BATTLE:
                self.current_screen = DOCUMENTATION
                self.doc_scroll = 0
            return True

        if (
            hasattr(self, "exec_button")
            and self.exec_button
            and self.exec_button.collidepoint(pos)
        ):
            if self.current_screen == BATTLE and self.battle.battle_active:
                if self.input_text.strip():
                    self.battle.player_turn(self.input_text)
                    if not self.battle.battle_active:
                        self.current_screen = MAIN_MENU
            return True

        for btn_id, btn_rect in self.buttons:
            if btn_rect.collidepoint(pos):
                if btn_id == "battle":
                    self.current_screen = BATTLE
                    self.battle.init_battle()
                elif btn_id == "interpreter":
                    self.current_screen = INTERPRETER_UPGRADE
                elif btn_id == "plugins":
                    self.current_screen = PLUGIN_MANAGER
                return True

        if self.current_screen == INTERPRETER_UPGRADE and hasattr(
            self, "upgrade_buttons"
        ):
            for btn in self.upgrade_buttons:
                if btn["up_rect"].collidepoint(pos):
                    success, msg = self.interpreter_upgrade.upgrade(btn["id"])
                    if not success:
                        self.show_notification(msg)
                    self.battle.add_log(msg)
                    return True
                if btn["down_rect"].collidepoint(pos):
                    success, msg = self.interpreter_upgrade.downgrade(btn["id"])
                    if not success:
                        self.show_notification(msg)
                    self.battle.add_log(msg)
                    return True

        if self.current_screen == PLUGIN_MANAGER and hasattr(self, "plugin_buttons"):
            for action, plugin_id, btn in self.plugin_buttons:
                if btn.collidepoint(pos):
                    if action == "uninstall":
                        success, msg = self.plugin_manager.uninstall(plugin_id)
                        if not success:
                            self.show_notification(msg)
                        self.battle.add_log(msg)
                    elif action == "install":
                        success, msg = self.plugin_manager.install(plugin_id)
                        if not success:
                            self.show_notification(msg)
                        self.battle.add_log(msg)
                    elif action == "buy":
                        success, msg = self.plugin_manager.buy(plugin_id)
                        if not success:
                            self.show_notification(msg)
                    elif action == "upgrade":
                        self.selected_upgrade_plugin = plugin_id
                        self.current_screen = PLUGIN_UPGRADE
                    return True

        if self.current_screen == PLUGIN_UPGRADE and hasattr(
            self, "plugin_selector_buttons"
        ):
            for plugin_id, btn in self.plugin_selector_buttons:
                if btn.collidepoint(pos):
                    self.selected_upgrade_plugin = plugin_id
                    return True

        if self.current_screen == PLUGIN_UPGRADE and hasattr(self, "upgrade_buttons"):
            for action, plugin_id, upgrade_id, btn in self.upgrade_buttons:
                if btn.collidepoint(pos):
                    if action == "up":
                        success, msg = self.plugin_upgrade.upgrade(
                            plugin_id, upgrade_id
                        )
                    else:
                        success, msg = self.plugin_upgrade.downgrade(
                            plugin_id, upgrade_id
                        )
                    self.battle.add_log(msg)
                    return True

        return False

    def handle_scroll(self, event):
        if self.current_screen == BATTLE:
            if event.button == 4:  # 向上
                self.battle_log_scroll -= 20
            elif event.button == 5:  # 向下
                self.battle_log_scroll += 20
            # 限制滚动范围
            max_scroll = max(0, len(self.battle.logs) * 20 - 100)
            self.battle_log_scroll = max(0, min(self.battle_log_scroll, max_scroll))
            return True
        elif self.current_screen == DOCUMENTATION:
            if event.button == 4:
                self.doc_scroll -= 30
            elif event.button == 5:
                self.doc_scroll += 30
            return True
        return False

    def handle_text_input(self, event):
        if self.current_screen != BATTLE:
            return False

        if not self.battle.battle_active:
            return False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RETURN and (
                pygame.key.get_mods() & pygame.KMOD_SHIFT
            ):
                self.input_text += "\n"
                return True
            elif event.key == pygame.K_RETURN:
                if self.input_text.strip():
                    self.battle.player_turn(self.input_text)
                return True
            elif event.key == pygame.K_BACKSPACE:
                self.input_text = self.input_text[:-1]
                return True
            elif event.key == pygame.K_ESCAPE:
                return False
            else:
                if event.unicode and event.unicode.isprintable():
                    self.input_text += event.unicode
                    return True

        return False
