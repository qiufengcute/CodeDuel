# game_state.py
import hashlib
import json
from tkinter import Tk, messagebox

from constants import (
    INITIAL_CAPACITY,
    INITIAL_LINE_LIMIT,
    INITIAL_PLAYER_HP,
    INITIAL_PP,
)


class GameState:
    def __init__(self):
        # 解释器全局升级
        self.capacity_lvl = 0  # 0-10, 最终5+10=15
        self.line_lvl = 0  # 0-5, 最终3+5=8
        self.atk_lvl = 0  # 0-20, 最终1.00+0.20=1.20
        self.def_lvl = 0  # 0-10, 最终1.00-0.10=0.90
        self.pp_reward_lvl = 0  # 0-5, 最终3+5=8

        # PP
        self.pp = INITIAL_PP

        # 当前波次
        self.wave = 1

        # 插件安装状态
        self.installed_plugins = []  # 插件ID列表

        # 插件购买状态
        self.shopped_plugins = []  # 插件ID列表

        # 所有插件升级状态
        self.plugin_upgrades = {
            "damage": {"cap": 0, "crit_rate": 0, "crit_dmg": 0, "true_dmg": 0},
            "damage_all": {"cap": 0, "decay": 0},
            "execute": {"threshold": 0},
            "poison": {"dmg": 0, "turns": 0},
            "broken_bomb": {"safety": 0},  # 0或1
            "shield": {"cap": 0, "persist": 0},
            "counter": {"cap": 0},
            "heal": {"cap": 0},
            "regen": {"amount": 0, "turns": 0},
        }

        # 玩家战斗状态
        self.last_battle_result = None
        self.player_hp = INITIAL_PLAYER_HP
        self.player_max_hp = INITIAL_PLAYER_HP
        self.player_shield = 0
        self.player_shield_turns = 0
        self.player_regen_amount = 0
        self.player_regen_turns = 0
        self.player_counter_damage = 0  # 本回合反击伤害
        self.player_buff_multiplier = 1.0  # 强化buff倍率
        self.broken_bomb_pending = False  # 待引爆的炸药
        self.player_poison_turns = 0  # 中毒回合数

        # 敌人
        self.enemies = []

    def get_capacity(self):
        return 6 + self.capacity_lvl

    def get_line_limit(self):
        return 2 + self.line_lvl

    def get_atk_multiplier(self):
        return 1.0 + self.atk_lvl * 0.01

    def get_def_multiplier(self):
        return max(0.7, 1.0 - self.def_lvl * 0.01)

    def get_pp_reward(self):
        return 3 + self.pp_reward_lvl

    def save(self, filename="save.json"):
        checksum_pwd = b"code_duel_save_checksum_pwd_123@!#$"
        data = {
            "capacity_lvl": self.capacity_lvl,
            "line_lvl": self.line_lvl,
            "atk_lvl": self.atk_lvl,
            "def_lvl": self.def_lvl,
            "pp_reward_lvl": self.pp_reward_lvl,
            "pp": self.pp,
            "wave": self.wave,
            "installed_plugins": self.installed_plugins,
            "shopped_plugins": self.shopped_plugins,
            "plugin_upgrades": self.plugin_upgrades,
            "checksum": checksum_pwd,
        }
        data["checksum"] = hashlib.sha256(str(data).encode("utf-8")).hexdigest()
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

    def load(self, filename="save.json"):
        try:
            with open(filename, "r", encoding="utf-8") as f:
                data = json.load(f)

            checksum = data.get("checksum", "")
            checksum_pwd = b"code_duel_save_checksum_pwd_123@!#$"
            data_calc_checksum = data.copy()
            data_calc_checksum["checksum"] = checksum_pwd

            if (
                hashlib.sha256(str(data_calc_checksum).encode("utf-8")).hexdigest()
                != checksum
            ):
                root = Tk()
                root.withdraw()

                if not messagebox.askyesno(
                    "错误",
                    "存档文件被修改，是否继续加载\n*如果你选择否，存档文件将被清空",
                    icon="warning",
                ):
                    return

            for key, value in data.items():
                if hasattr(self, key):
                    setattr(self, key, value)
            return True
        except:
            return False
