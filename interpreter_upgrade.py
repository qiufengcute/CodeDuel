# interpreter_upgrade.py
from plugin_manager import PluginManager


class InterpreterUpgrade:
    def __init__(self, state):
        self.state = state

    def get_upgrades(self):
        """返回所有解释器升级项"""
        return [
            {
                "id": "capacity",
                "name": "协议容量",
                "current_lvl": self.state.capacity_lvl,
                "max_lvl": 10,
                "value": lambda: self.state.get_capacity(),
                "unit": "",
                "cost": lambda lvl: 5,
                "on_upgrade": lambda: setattr(
                    self.state, "capacity_lvl", self.state.capacity_lvl + 1
                ),
            },
            {
                "id": "line",
                "name": "代码行数",
                "current_lvl": self.state.line_lvl,
                "max_lvl": 3,
                "value": lambda: self.state.get_line_limit(),
                "unit": "",
                "cost": lambda lvl: 3 + lvl // 2,
                "on_upgrade": lambda: setattr(
                    self.state, "line_lvl", self.state.line_lvl + 1
                ),
            },
            {
                "id": "atk",
                "name": "攻击倍率",
                "current_lvl": self.state.atk_lvl,
                "max_lvl": 20,
                "value": lambda: f"{self.state.get_atk_multiplier():.2f}",
                "unit": "x",
                "cost": lambda lvl: 2 + lvl // 5,
                "on_upgrade": lambda: setattr(
                    self.state, "atk_lvl", self.state.atk_lvl + 1
                ),
            },
            {
                "id": "def",
                "name": "减伤倍率",
                "current_lvl": self.state.def_lvl,
                "max_lvl": 10,
                "value": lambda: f"{self.state.get_def_multiplier():.2f}",
                "unit": "x",
                "cost": lambda lvl: 2 + lvl // 3,
                "on_upgrade": lambda: setattr(
                    self.state, "def_lvl", self.state.def_lvl + 1
                ),
            },
            {
                "id": "pp_reward",
                "name": "胜利奖励",
                "current_lvl": self.state.pp_reward_lvl,
                "max_lvl": 5,
                "value": lambda: self.state.get_pp_reward(),
                "unit": "PP",
                "cost": lambda lvl: 4 + lvl // 2,
                "on_upgrade": lambda: setattr(
                    self.state, "pp_reward_lvl", self.state.pp_reward_lvl + 1
                ),
            },
        ]

    def upgrade(self, upgrade_id):
        for up in self.get_upgrades():
            if up["id"] == upgrade_id:
                current = up["current_lvl"]
                if current >= up["max_lvl"]:
                    return False, "已达满级"
                cost = up["cost"](current)
                if self.state.pp < cost:
                    return False, f"需要 {cost} PP"
                self.state.pp -= cost
                up["on_upgrade"]()
                return True, f"{up['name']} 升级成功"
        return False, "未知升级项"

    def downgrade(self, upgrade_id):
        for up in self.get_upgrades():
            if up["id"] == upgrade_id:
                current = up["current_lvl"]
                if current <= 0:
                    return False, "无法降级"

                if upgrade_id == "capacity":
                    pm = PluginManager(self.state)
                    used_capacity = pm.get_used_capacity()
                    new_capacity = self.state.get_capacity() - 1

                    if used_capacity > new_capacity:
                        return (
                            False,
                            f"无法降级！当前已安装插件占用 {used_capacity} 容量，降级后容量为 {new_capacity}，请先卸载部分插件",
                        )

                refund = max(1, int(up["cost"](current - 1) * 0.8))
                self.state.pp += refund
                setattr(self.state, up["id"] + "_lvl", current - 1)
                return True, f"{up['name']} 降级，返还 {refund} PP"
        return False, "未知升级项"
