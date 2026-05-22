# plugin_upgrade.py

class PluginUpgrade:
    """管理所有插件的升级项"""
    
    # 所有插件的升级定义
    PLUGIN_UPGRADES = {
        'damage': {
            'name': '单体攻击',
            'upgrades': [
                {'id': 'cap', 'name': '伤害上限', 'base': 8, 'per_level': 1, 'max': 12, 'unit': '', 'cost': 2},
                {'id': 'crit_rate', 'name': '暴击率', 'base': 5, 'per_level': 1, 'max': 15, 'unit': '%', 'cost': 2},
                {'id': 'crit_dmg', 'name': '暴击伤害', 'base': 120, 'per_level': 2, 'max': 15, 'unit': '%', 'cost': 2},
                {'id': 'true_dmg', 'name': '真伤概率', 'base': 0, 'per_level': 1, 'max': 15, 'unit': '%', 'cost': 2},
            ]
        },
        'damage_all': {
            'name': '群体攻击',
            'upgrades': [
                {'id': 'cap', 'name': '伤害上限', 'base': 8, 'per_level': 1, 'max': 12, 'unit': '', 'cost': 2},
                {'id': 'decay', 'name': '群攻衰减', 'base': 100, 'per_level': -5, 'max': 6, 'unit': '%', 'cost': 2},
            ]
        },
        'execute': {
            'name': '斩杀',
            'upgrades': [
                {'id': 'threshold', 'name': '斩杀线', 'base': 15, 'per_level': 1, 'max': 15, 'unit': '%', 'cost': 3},
            ]
        },
        'poison': {
            'name': '中毒',
            'upgrades': [
                {'id': 'dmg', 'name': '中毒伤害', 'base': 5, 'per_level': 1, 'max': 10, 'unit': '', 'cost': 2},
                {'id': 'turns', 'name': '中毒回合', 'base': 2, 'per_level': 1, 'max': 6, 'unit': '回合', 'cost': 2},
            ]
        },
        'broken_bomb': {
            'name': '损坏炸药',
            'upgrades': [
                {'id': 'safety', 'name': '炸药安全性校准', 'base': 0, 'per_level': 1, 'max': 1, 'unit': '', 'cost': 20, 'one_time': True},
            ]
        },
        'shield': {
            'name': '护盾',
            'upgrades': [
                {'id': 'cap', 'name': '护盾上限', 'base': 10, 'per_level': 2, 'max': 10, 'unit': '', 'cost': 2},
                {'id': 'persist', 'name': '持久回合', 'base': 1, 'per_level': 0.5, 'max': 4, 'unit': '回合', 'cost': 2},
            ]
        },
        'counter': {
            'name': '反击',
            'upgrades': [
                {'id': 'cap', 'name': '反击伤害上限', 'base': 10, 'per_level': 2, 'max': 10, 'unit': '', 'cost': 2},
            ]
        },
        'heal': {
            'name': '治疗',
            'upgrades': [
                {'id': 'cap', 'name': '治疗上限', 'base': 6, 'per_level': 1, 'max': 9, 'unit': '', 'cost': 2},
            ]
        },
        'regen': {
            'name': '自愈',
            'upgrades': [
                {'id': 'amount', 'name': '自愈量', 'base': 0, 'per_level': 1, 'max': 8, 'unit': '', 'cost': 2},
                {'id': 'turns', 'name': '持续回合', 'base': 3, 'per_level': 0, 'max': 0, 'unit': '回合', 'cost': 0, 'fixed': 3},
            ]
        },
    }
    
    def __init__(self, state):
        self.state = state
    
    def get_value(self, plugin_id, upgrade_id):
        """获取当前升级值"""
        lvl = self.state.plugin_upgrades.get(plugin_id, {}).get(upgrade_id, 0)
        upgrade_def = self._get_upgrade_def(plugin_id, upgrade_id)
        if not upgrade_def:
            return 0
        if 'fixed' in upgrade_def:
            return upgrade_def['fixed']
        return upgrade_def['base'] + lvl * upgrade_def['per_level']
    
    def get_current_lvl(self, plugin_id, upgrade_id):
        """获取当前等级"""
        return self.state.plugin_upgrades.get(plugin_id, {}).get(upgrade_id, 0)
    
    def get_max_lvl(self, plugin_id, upgrade_id):
        """获取最大等级"""
        upgrade_def = self._get_upgrade_def(plugin_id, upgrade_id)
        return upgrade_def.get('max', 0) if upgrade_def else 0
    
    def get_cost(self, plugin_id, upgrade_id):
        """获取升级消耗"""
        current = self.get_current_lvl(plugin_id, upgrade_id)
        upgrade_def = self._get_upgrade_def(plugin_id, upgrade_id)
        if not upgrade_def:
            return 999
        base_cost = upgrade_def.get('cost', 2)
        return base_cost + current // 3  # 每3级增加1PP
    
    def _get_upgrade_def(self, plugin_id, upgrade_id):
        """获取升级项定义"""
        plugin = self.PLUGIN_UPGRADES.get(plugin_id)
        if not plugin:
            return None
        for up in plugin['upgrades']:
            if up['id'] == upgrade_id:
                return up
        return None
    
    def upgrade(self, plugin_id, upgrade_id):
        """执行升级"""
        current = self.get_current_lvl(plugin_id, upgrade_id)
        max_lvl = self.get_max_lvl(plugin_id, upgrade_id)
        if max_lvl == 0:
            return False, "无法升级"
        if current >= max_lvl:
            return False, "已达满级"
        
        cost = self.get_cost(plugin_id, upgrade_id)
        if self.state.pp < cost:
            return False, f"需要 {cost} PP"
        
        self.state.pp -= cost
        if plugin_id not in self.state.plugin_upgrades:
            self.state.plugin_upgrades[plugin_id] = {}
        self.state.plugin_upgrades[plugin_id][upgrade_id] = current + 1
        
        upgrade_def = self._get_upgrade_def(plugin_id, upgrade_id)
        new_value = self.get_value(plugin_id, upgrade_id)
        return True, f"{upgrade_def['name']} 升级 → {new_value}{upgrade_def['unit']}"
    
    def downgrade(self, plugin_id, upgrade_id):
        """降级，返还80%PP"""
        current = self.get_current_lvl(plugin_id, upgrade_id)
        if current <= 0:
            return False, "无法降级"
        
        cost = self.get_cost(plugin_id, upgrade_id)
        # 降级时返还上一级的花费的80%
        prev_cost = self.get_cost(plugin_id, upgrade_id) - 1  # 粗略估算
        refund = max(1, int(prev_cost * 0.8))
        
        self.state.pp += refund
        self.state.plugin_upgrades[plugin_id][upgrade_id] = current - 1
        
        upgrade_def = self._get_upgrade_def(plugin_id, upgrade_id)
        new_value = self.get_value(plugin_id, upgrade_id)
        return True, f"{upgrade_def['name']} 降级 → {new_value}{upgrade_def['unit']}"
    
    def get_all_upgrades(self, plugin_id):
        """获取某个插件的所有升级项（含当前值）"""
        plugin = self.PLUGIN_UPGRADES.get(plugin_id)
        if not plugin:
            return []
        result = []
        for up in plugin['upgrades']:
            current_lvl = self.get_current_lvl(plugin_id, up['id'])
            current_value = self.get_value(plugin_id, up['id'])
            result.append({
                'id': up['id'],
                'name': up['name'],
                'current_lvl': current_lvl,
                'max_lvl': up['max'],
                'current_value': current_value,
                'unit': up.get('unit', ''),
                'cost': self.get_cost(plugin_id, up['id']),
                'one_time': up.get('one_time', False),
            })
        return result