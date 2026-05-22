# battle.py
import random
import re

from constants import INITIAL_PLAYER_HP


class AttrDict(dict):
    """支持属性访问的只读字典"""

    def __getattr__(self, name):
        if name not in self:
            raise AttributeError(f"No attribute '{name}'")
        return self[name]

    def __setitem__(self, key, value):
        # 禁止修改键值对
        raise AttributeError("AttrDict is read-only")


class BattleSystem:
    def __init__(self, state, plugin_upgrade):
        self.state = state
        self.plugin_upgrade = plugin_upgrade
        self.logs = []
        self.battle_active = True
        self.current_code = ""
        self.broken_bomb_pending = False  # 待引爆的炸药
        self.broken_bomb_safety = False  # 是否已升级安全校准

    def add_log(self, msg):
        self.logs.append(msg)
        if len(self.logs) > 30:
            self.logs.pop(0)

    def init_battle(self):
        """初始化战斗"""
        self.battle_active = True
        self.state.player_hp = INITIAL_PLAYER_HP
        self.state.player_shield = 0
        self.state.player_shield_turns = 0
        self.state.player_regen_amount = 0
        self.state.player_regen_turns = 0
        self.state.player_counter_damage = 0
        self.state.player_buff_multiplier = 1.0
        self.state.player_poison_turns = 0
        self.broken_bomb_pending = False
        self.broken_bomb_safety = (
            self.plugin_upgrade.get_value("broken_bomb", "safety") > 0
        )
        self.logs = []
        self.spawn_enemies()
        self.add_log("=== 战斗开始 ===")

    def spawn_enemies(self):
        """生成敌人"""
        wave = self.state.wave
        self.state.enemies = []

        if wave % 10 == 0:
            # BOSS关
            self.state.enemies.append(
                {
                    "name": "虚空领主",
                    "hp": 150,
                    "max_hp": 150,
                    "shield": 10,
                    "attack_min": 15,
                    "attack_max": 25,
                    "poison_turns": 0,
                    "is_boss": True,
                    "enraged": False,
                }
            )
            self.add_log("虚空领主出现了！")
        else:
            # 普通关
            count = random.randint(1, 3)
            for i in range(count):
                if wave < 4:
                    enemy = {
                        "name": "虚空爬虫",
                        "hp": 50,
                        "max_hp": 50,
                        "shield": 0,
                        "attack_min": 6,
                        "attack_max": 12,
                        "poison_turns": 0,
                    }
                elif wave < 7:
                    enemy = {
                        "name": "虚空爬虫" if random.random() > 0.5 else "虚空法师",
                        "hp": 60,
                        "max_hp": 60,
                        "shield": 5 if random.random() > 0.7 else 0,
                        "attack_min": 8,
                        "attack_max": 15,
                        "poison_turns": 0,
                    }
                else:
                    enemy = {
                        "name": "虚空法师" if random.random() > 0.5 else "虚空护盾使",
                        "hp": 80,
                        "max_hp": 80,
                        "shield": 5,
                        "attack_min": 10,
                        "attack_max": 18,
                        "poison_turns": 0,
                    }
                self.state.enemies.append(enemy)
        self.add_log(f"第{wave}波敌人出现，共{len(self.state.enemies)}个敌人")

    def enemy_turn(self):
        """敌人回合"""
        if not self.state.enemies:
            return

        # 玩家中毒效果
        if (
            hasattr(self.state, "player_poison_turns")
            and self.state.player_poison_turns > 0
        ):
            poison_dmg = min(15, 3 + self.state.wave // 5)
            self.state.player_hp = max(0, self.state.player_hp - poison_dmg)
            self.state.player_poison_turns -= 1
            self.add_log(
                f"你中毒了！受到 {poison_dmg} 伤害，剩余 {self.state.player_poison_turns} 回合"
            )

        total_damage = 0
        for enemy in self.state.enemies:
            # BOSS每回合恢复5点护盾
            if enemy.get("is_boss", False) or enemy["name"] == "虚空护盾使":
                enemy["shield"] = min(20, enemy.get("shield", 0) + 5)

            # 中毒效果（BOSS免疫）
            if not enemy.get("is_boss", False) and enemy.get("poison_turns", 0) > 0:
                poison_dmg = self.plugin_upgrade.get_value("poison", "dmg")
                dmg = poison_dmg
                enemy["hp"] = max(0, enemy["hp"] - dmg)
                enemy["poison_turns"] -= 1
                self.add_log(f"{enemy['name']} 中毒受到 {dmg} 伤害")
                if enemy["hp"] <= 0:
                    continue

            # 虚空法师施毒
            if enemy["name"] == "虚空法师" and not enemy.get("is_boss", False):
                if random.random() < 0.2:  # 20%概率施毒
                    poison_turns = 2
                    self.state.player_poison_turns = poison_turns
                    self.add_log(f"{enemy['name']} 对你施毒！持续 {poison_turns} 回合")

            # BOSS狂暴机制
            if enemy.get("is_boss", False):
                hp_pct = enemy["hp"] / enemy["max_hp"]
                if hp_pct < 0.3 and not enemy.get("enraged", False):
                    enemy["enraged"] = True
                    enemy["attack_min"] = 30
                    enemy["attack_max"] = 40
                    self.add_log(f"{enemy['name']} 进入狂暴状态！攻击力翻倍！")

            # 攻击
            dmg = random.randint(enemy["attack_min"], enemy["attack_max"])
            total_damage += dmg

        # 移除死亡敌人
        self.state.enemies = [e for e in self.state.enemies if e["hp"] > 0]

        if not self.state.enemies:
            self.battle_end(win=True)
            return

        # 计算伤害
        def_mult = self.state.get_def_multiplier()
        final_damage = int(total_damage * def_mult)

        # 护盾减伤
        blocked = min(self.state.player_shield, final_damage)
        self.state.player_shield -= blocked
        actual_damage = final_damage - blocked

        # 反击
        if self.state.player_counter_damage > 0 and actual_damage > 0:
            counter_dmg = min(
                self.state.player_counter_damage,
                self.plugin_upgrade.get_value("counter", "cap"),
            )
            if len(self.state.enemies) > 0:
                self.state.enemies[0]["hp"] = max(
                    0, self.state.enemies[0]["hp"] - counter_dmg
                )
                self.add_log(f"反击造成 {counter_dmg} 伤害")

        self.state.player_hp = max(0, self.state.player_hp - actual_damage)
        self.add_log(f"敌人攻击造成 {actual_damage} 伤害 (格挡 {blocked})")

        # 护盾持续回合递减
        if self.state.player_shield_turns > 0:
            self.state.player_shield_turns -= 1
            if self.state.player_shield_turns <= 0:
                self.state.player_shield = 0

        # 自愈
        if self.state.player_regen_turns > 0:
            regen_amount = self.plugin_upgrade.get_value("regen", "amount")
            if regen_amount > 0:
                self.state.player_hp = min(
                    self.state.player_max_hp, self.state.player_hp + regen_amount
                )
                self.state.player_regen_turns -= 1
                self.add_log(f"自愈恢复 {regen_amount} 生命")

        # 重置反击和buff
        self.state.player_counter_damage = 0
        self.state.player_buff_multiplier = 1.0

        if self.battle_active and self.state.player_hp <= 0:
            self.battle_end(win=False)

    def count_effective_lines(self, code):
        """计算有效行数（排除注释、条件语句）"""
        lines = code.strip().split("\n")
        effective = 0
        for line in lines:
            stripped = line.strip()
            if not stripped:
                continue
            if stripped.startswith("#"):
                continue
            # 条件语句不计入行数
            if (
                stripped.startswith("if ")
                or stripped.startswith("elif ")
                or stripped.startswith("else:")
                or stripped.startswith("else\n")
            ):
                continue
            effective += 1
        return effective

    def build_safe_globals(self):
        """构建安全执行环境（支持玩家和敌人状态读取）"""
        safe_globals = {
            "__builtins__": {
                "len": len,
                "range": range,
                "min": min,
                "max": max,
                "sum": sum,
                "print": lambda x: self.add_log(str(x)),
            },
            "damage": self.do_damage,
            "damage_all": self.do_damage_all,
            "execute": self.do_execute,
            "poison": self.do_poison,
            "shield": self.do_shield,
            "counter": self.do_counter,
            "heal": self.do_heal,
            "regen": self.do_regen,
        }

        # 玩家状态
        safe_globals["player"] = AttrDict(
            {
                "hp": self.state.player_hp,
                "max_hp": self.state.player_max_hp,
                "shield": self.state.player_shield,
            }
        )

        # 敌人状态
        enemies_list = []
        for i, enemy in enumerate(self.state.enemies):
            # 确定敌人类型
            if enemy.get("is_boss"):
                enemy_type = "boss"
            elif enemy["name"] == "虚空法师":
                enemy_type = "mage"
            else:
                enemy_type = "crawler"

            enemies_list.append(
                AttrDict(
                    {
                        "hp": enemy["hp"],
                        "max_hp": enemy["max_hp"],
                        "shield": enemy.get("shield", 0),
                        "type": enemy_type,
                        "is_boss": enemy.get("is_boss", False),
                        "index": i,
                    }
                )
            )
        safe_globals["enemies"] = enemies_list
        safe_globals["enemies_count"] = len(enemies_list)

        return safe_globals

    def execute_instruction(self, line):
        """执行单条指令"""
        line = line.strip()
        if not line or line.startswith("#"):
            return True

        # 解析指令
        # damage(idx, val)
        damage_match = re.match(
            r"damage\s*\(\s*(\d+)\s*,\s*(\d+)\s*\)", line, re.IGNORECASE
        )
        # damage_all(val)
        damage_all_match = re.match(
            r"damage_all\s*\(\s*(\d+)\s*\)", line, re.IGNORECASE
        )
        # execute(idx, threshold)
        execute_match = re.match(
            r"execute\s*\(\s*(\d+)\s*,\s*(\d+)\s*\)", line, re.IGNORECASE
        )
        # poison(idx, turns)
        poison_match = re.match(
            r"poison\s*\(\s*(\d+)\s*,\s*(\d+)\s*\)", line, re.IGNORECASE
        )
        # broken_bomb()
        bomb_match = re.match(r"broken_bomb\s*\(\s*\)", line, re.IGNORECASE)
        # shield(val)
        shield_match = re.match(r"shield\s*\(\s*(\d+)\s*\)", line, re.IGNORECASE)
        # counter(val)
        counter_match = re.match(r"counter\s*\(\s*(\d+)\s*\)", line, re.IGNORECASE)
        # heal(val)
        heal_match = re.match(r"heal\s*\(\s*(\d+)\s*\)", line, re.IGNORECASE)
        # regen(val)
        regen_match = re.match(r"regen\s*\(\s*(\d+)\s*\)", line, re.IGNORECASE)

        # 检查插件是否已安装
        installed = self.state.installed_plugins

        if damage_match:
            if "damage" not in installed:
                self.add_log("未安装 damage 插件")
                return True
            idx = int(damage_match.group(1))
            val = int(damage_match.group(2))
            self.do_damage(idx, val, is_all=False)

        elif damage_all_match:
            if "damage_all" not in installed:
                self.add_log("未安装 damage_all 插件")
                return True
            val = int(damage_all_match.group(1))
            self.do_damage_all(val)

        elif execute_match:
            if "execute" not in installed:
                self.add_log("未安装 execute 插件")
                return True
            idx = int(execute_match.group(1))
            threshold = int(execute_match.group(2))
            self.do_execute(idx, threshold)

        elif poison_match:
            if "poison" not in installed:
                self.add_log("未安装 poison 插件")
                return True
            idx = int(poison_match.group(1))
            turns = int(poison_match.group(2))
            self.do_poison(idx, turns)

        elif bomb_match:
            if "broken_bomb" not in installed:
                self.add_log("未安装 broken_bomb 插件")
                return True
            self.do_broken_bomb()

        elif shield_match:
            if "shield" not in installed:
                self.add_log("未安装 shield 插件")
                return True
            val = int(shield_match.group(1))
            self.do_shield(val)

        elif counter_match:
            if "counter" not in installed:
                self.add_log("未安装 counter 插件")
                return True
            val = int(counter_match.group(1))
            self.do_counter(val)

        elif heal_match:
            if "heal" not in installed:
                self.add_log("未安装 heal 插件")
                return True
            val = int(heal_match.group(1))
            self.do_heal(val)

        elif regen_match:
            if "regen" not in installed:
                self.add_log("未安装 regen 插件")
                return True
            val = int(regen_match.group(1))
            self.do_regen(val)

        return True

    def do_damage(self, idx, val, is_all=False):
        """单体攻击"""
        if idx >= len(self.state.enemies):
            self.add_log(f"敌人索引 {idx} 不存在")
            return

        enemy = self.state.enemies[idx]
        cap = self.plugin_upgrade.get_value("damage", "cap")
        crit_rate = self.plugin_upgrade.get_value("damage", "crit_rate")
        crit_dmg = self.plugin_upgrade.get_value("damage", "crit_dmg")
        true_dmg = self.plugin_upgrade.get_value("damage", "true_dmg")

        dmg = min(val, cap)

        # 暴击判定
        is_crit = random.randint(1, 100) <= crit_rate
        if is_crit:
            dmg = int(dmg * crit_dmg / 100)

        # 真伤判定
        is_true = random.randint(1, 100) <= true_dmg

        # 攻击倍率
        dmg = int(dmg * self.state.get_atk_multiplier())

        shield_broken = False

        if not is_true:
            if enemy.get("shield", 0) > 0:
                # 有护盾：伤害打护盾，溢出部分打血量
                shield_low = min(enemy["shield"], dmg)
                if dmg >= enemy["shield"]:
                    # 伤害刚好破盾或溢出
                    shield_broken = True
                    dmg -= enemy["shield"]
                    enemy["shield"] = 0
                    enemy["hp"] -= dmg
                else:
                    enemy["shield"] -= dmg
                self.add_log(
                    f"护盾减少 {shield_low}"
                    + ("，护盾被击破！" if shield_broken else "")
                )
            else:
                # 无护盾：正常扣血
                dmg = min(dmg, enemy["hp"])
                enemy["hp"] -= dmg

            if enemy["name"] == "虚空护盾使" and enemy["hp"] < 0:
                self.add_log("虚空护盾使执行了伤害溢出回退！")
                enemy["hp"] = min(-enemy["hp"], enemy["max_hp"])
        else:
            # 真伤：无视护盾和溢出回退，直接扣血
            dmg = min(dmg, enemy["hp"])
            enemy["hp"] -= dmg
            self.add_log(f"真伤无视护盾！")

        crit_text = "暴击! " if is_crit else ""
        true_text = "真伤! " if is_true else ""
        self.add_log(f"对 {enemy['name']} 造成 {dmg} 伤害 {crit_text}{true_text}")

    def do_damage_all(self, val):
        """群体攻击"""
        if "damage_all" not in self.state.installed_plugins:
            return
        cap = self.plugin_upgrade.get_value("damage_all", "cap")
        decay = self.plugin_upgrade.get_value("damage_all", "decay")

        base_dmg = min(val, cap)
        for enemy in self.state.enemies:
            dmg = int(base_dmg * decay / 100)
            dmg = int(dmg * self.state.get_atk_multiplier())

            # 群体攻击默认无真伤
            shield_broken = False

            if enemy.get("shield", 0) > 0:
                shield_low = min(enemy["shield"], dmg)
                if dmg >= enemy["shield"]:
                    shield_broken = True
                    dmg -= enemy["shield"]
                    enemy["shield"] = 0
                    enemy["hp"] -= dmg
                else:
                    enemy["shield"] -= dmg
                self.add_log(
                    f"护盾减少 {shield_low}"
                    + ("，护盾被击破！" if shield_broken else "")
                )
            else:
                dmg = min(dmg, enemy["hp"])
                enemy["hp"] -= dmg

            if enemy["name"] == "虚空护盾使" and enemy["hp"] < 0:
                self.add_log("虚空护盾使执行了伤害溢出回退！")
                enemy["hp"] = min(-enemy["hp"], enemy["max_hp"])

            self.add_log(f"对 {enemy['name']} 造成 {dmg} 伤害")

            if enemy["hp"] <= 0:
                self.add_log(f"{enemy['name']} 已死亡")

    def do_execute(self, idx, threshold):
        """斩杀"""
        if idx >= len(self.state.enemies):
            self.add_log(f"敌人索引 {idx} 不存在")
            return

        enemy = self.state.enemies[idx]
        threshold_pct = threshold
        current_pct = enemy["hp"] / enemy["max_hp"] * 100

        if current_pct <= threshold_pct:
            enemy["hp"] = 0
            self.add_log(f"斩杀！{enemy['name']} 已死亡")
        else:
            self.add_log(
                f"斩杀失败，{enemy['name']} 当前血量 {current_pct:.1f}% > {threshold_pct}%"
            )

    def do_poison(self, idx, turns):
        """中毒"""
        if idx >= len(self.state.enemies):
            self.add_log(f"敌人索引 {idx} 不存在")
            return

        max_turns = self.plugin_upgrade.get_value("poison", "turns")
        actual_turns = min(turns, max_turns)
        enemy = self.state.enemies[idx]
        enemy["poison_turns"] = actual_turns
        self.add_log(f"{enemy['name']} 中毒，持续 {actual_turns} 回合")

    def do_broken_bomb(self):
        """损坏炸药 - 赌狗专用"""
        self.broken_bomb_pending = True
        self.add_log("损坏炸药已安置，下一回合引爆...")

    def trigger_broken_bomb(self):
        """触发炸药爆炸"""
        if not self.broken_bomb_pending:
            return

        self.broken_bomb_pending = False
        safety = self.broken_bomb_safety

        # 概率分布
        if safety:
            # 升级后：20%全死，40%随机死一个+半血，40%无事发生
            r = random.randint(1, 100)
            if r <= 20:
                self.add_log("炸药引爆！敌方全体死亡！")
                self.state.enemies = []
            elif r <= 60:  # 20-60 = 40%
                if len(self.state.enemies) > 0:
                    dead_idx = random.randint(0, len(self.state.enemies) - 1)
                    self.add_log(
                        f"炸药引爆！{self.state.enemies[dead_idx]['name']} 死亡"
                    )
                    self.state.enemies.pop(dead_idx)
                    if len(self.state.enemies) > 0:
                        half_idx = random.randint(0, len(self.state.enemies) - 1)
                        self.state.enemies[half_idx]["hp"] = max(
                            1, self.state.enemies[half_idx]["hp"] // 2
                        )
                        self.add_log(
                            f"{self.state.enemies[half_idx]['name']} 受到重创，半血！"
                        )
            else:
                self.add_log("炸药哑火了... 无事发生")
        else:
            # 升级前：20%全死，30%随机死+半血，30%无事发生，20%自己炸到1血
            r = random.randint(1, 100)
            if r <= 20:
                self.add_log("炸药引爆！敌方全体死亡！")
                self.state.enemies = []
            elif r <= 50:  # 20-50 = 30%
                if len(self.state.enemies) > 0:
                    dead_idx = random.randint(0, len(self.state.enemies) - 1)
                    self.add_log(
                        f"炸药引爆！{self.state.enemies[dead_idx]['name']} 死亡"
                    )
                    self.state.enemies.pop(dead_idx)
                    if len(self.state.enemies) > 0:
                        half_idx = random.randint(0, len(self.state.enemies) - 1)
                        self.state.enemies[half_idx]["hp"] = max(
                            1, self.state.enemies[half_idx]["hp"] // 2
                        )
                        self.add_log(
                            f"{self.state.enemies[half_idx]['name']} 受到重创，半血！"
                        )
            elif r <= 80:  # 50-80 = 30%
                self.add_log("炸药哑火了... 无事发生")
            else:
                self.state.player_hp = 1
                self.add_log("炸药失控！你自己被炸到只剩1血！")

    def do_shield(self, val):
        """护盾"""
        cap = self.plugin_upgrade.get_value("shield", "cap")
        persist = self.plugin_upgrade.get_value("shield", "persist")
        actual = min(val, cap)
        self.state.player_shield += actual
        self.state.player_shield_turns = 1 + int(persist)
        self.add_log(f"获得 {actual} 护盾，持续 {self.state.player_shield_turns} 回合")

    def do_counter(self, val):
        """反击"""
        cap = self.plugin_upgrade.get_value("counter", "cap")
        actual = min(val, cap)
        self.state.player_counter_damage = actual
        self.add_log(f"进入反击姿态，反击伤害 {actual}")

    def do_heal(self, val):
        """治疗"""
        cap = self.plugin_upgrade.get_value("heal", "cap")
        actual = min(val, cap)
        self.state.player_hp = min(
            self.state.player_max_hp, self.state.player_hp + actual
        )
        self.add_log(f"治疗 {actual} 生命")

    def do_regen(self, val):
        """自愈"""
        amount = self.plugin_upgrade.get_value("regen", "amount")
        turns = self.plugin_upgrade.get_value("regen", "turns")
        actual_amount = min(val, amount)
        self.state.player_regen_amount = actual_amount
        self.state.player_regen_turns = turns
        self.add_log(f"获得自愈，每回合恢复 {actual_amount}，持续 {turns} 回合")

    def player_turn(self, code):
        """玩家回合"""
        # 先触发炸药爆炸（如果上一回合用了）
        self.trigger_broken_bomb()

        if not self.state.enemies:
            self.battle_end(win=True)
            return

        # 计算有效行数（排除注释和条件语句）
        effective_lines = self.count_effective_lines(code)
        line_limit = self.state.get_line_limit()

        if effective_lines > line_limit:
            self.add_log(
                f"有效指令行数超限 ({effective_lines} > {line_limit})，条件语句不计入"
            )
            return

        # 构建安全执行环境并执行代码
        safe_globals = self.build_safe_globals()

        try:
            exec(code, safe_globals)
        except Exception as e:
            self.add_log(f"代码执行错误: {e}")
            return

        # 移除死亡敌人
        self.state.enemies = [e for e in self.state.enemies if e["hp"] > 0]

        if (
            self.battle_active
            and self.state.player_hp > 0
            and len(self.state.enemies) > 0
        ):
            self.enemy_turn()

        if self.battle_active and not self.state.enemies:
            self.battle_end(win=True)
            return

        if self.battle_active and self.state.player_hp <= 0:
            self.battle_end(win=False)
            return

    def battle_end(self, win):
        """战斗结束"""
        if not self.battle_active:
            return
        self.battle_active = False
        if win:
            pp_reward = self.state.get_pp_reward()
            self.state.pp += pp_reward
            self.state.wave += 1
            self.state.last_battle_result = "win"
            self.add_log(f"胜利！获得 {pp_reward} PP")
            self.add_log(f"准备进入第 {self.state.wave} 波...")
        else:
            # 惩罚：扣除当前PP的10%
            pp_loss = min(50, self.state.pp // 10)
            # 防止扣成负数
            pp_loss = min(pp_loss, self.state.pp)
            self.state.pp -= pp_loss
            self.state.wave = 1
            self.state.last_battle_result = "lose"
            self.add_log(f"失败！损失 {pp_loss} PP")
            self.add_log(f"游戏结束！最终波次: {self.state.wave}")

    def next_wave(self):
        """进入下一波"""
        self.battle_active = True
        self.spawn_enemies()
        self.state.player_hp = self.state.player_max_hp
        self.state.player_shield = 0
        self.state.player_shield_turns = 0
        self.state.player_regen_turns = 0
        self.state.player_counter_damage = 0
        self.state.player_buff_multiplier = 1.0
        self.state.player_poison_turns = 0
        self.broken_bomb_pending = False
        self.add_log(f"=== 第 {self.state.wave} 波开始 ===")
