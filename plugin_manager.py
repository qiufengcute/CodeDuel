# plugin_manager.py

class PluginManager:
    """管理插件的购买、安装、卸载"""
    
    # 插件定义
    ALL_PLUGINS = {
        'damage': {
            'name': '单体攻击',
            'capacity': 1,
            'cost': 0,  # 默认拥有
            'default': True,
        },
        'damage_all': {
            'name': '群体攻击',
            'capacity': 2,
            'cost': 5,
            'default': False,
        },
        'execute': {
            'name': '斩杀',
            'capacity': 3,
            'cost': 8,
            'default': False,
        },
        'poison': {
            'name': '中毒',
            'capacity': 2,
            'cost': 4,
            'default': False,
        },
        'broken_bomb': {
            'name': '损坏炸药',
            'capacity': 2,
            'cost': 6,
            'default': False,
        },
        'shield': {
            'name': '护盾',
            'capacity': 1,
            'cost': 3,
            'default': False,
        },
        'counter': {
            'name': '反击',
            'capacity': 2,
            'cost': 5,
            'default': False,
        },
        'heal': {
            'name': '治疗',
            'capacity': 1,
            'cost': 3,
            'default': False,
        },
        'regen': {
            'name': '自愈',
            'capacity': 2,
            'cost': 4,
            'default': False,
        },
    }
    
    def __init__(self, state):
        self.state = state
    
    def get_installed_plugins(self):
        """获取已安装插件列表"""
        return self.state.installed_plugins
    
    def get_shopped_plugins(self):
        """获取已安装插件列表"""
        return self.state.shopped_plugins
    
    def get_all_plugins_info(self):
        """获取所有插件信息（含安装状态）"""
        result = []
        for plugin_id, plugin in self.ALL_PLUGINS.items():
            installed = plugin_id in self.state.installed_plugins
            shopped = plugin_id in self.state.shopped_plugins
            result.append({
                'id': plugin_id,
                'name': plugin['name'],
                'capacity': plugin['capacity'],
                'cost': plugin['cost'],
                'default': plugin['default'],
                'installed': installed,
                'shopped': shopped
            })
        return result
    
    def get_used_capacity(self):
        """获取已使用的协议容量"""
        total = 0
        for plugin_id in self.state.installed_plugins:
            if plugin_id in self.ALL_PLUGINS:
                total += self.ALL_PLUGINS[plugin_id]['capacity']
        return total
    
    def can_install(self, plugin_id):
        """检查是否可以安装插件"""
        if plugin_id in self.state.installed_plugins:
            return False, "插件已安装"
        plugin = self.ALL_PLUGINS.get(plugin_id)
        if not plugin:
            return False, "未知插件"
        
        # 检查是否已购买（如果cost>0且不在已安装中，需要先购买）
        if plugin['cost'] > 0 and plugin_id not in self.state.installed_plugins:
            return False, "请先购买此插件"
        
        new_capacity = self.get_used_capacity() + plugin['capacity']
        if new_capacity > self.state.get_capacity():
            return False, f"协议容量不足 (需要{plugin['capacity']})"
        return True, ""
    
    def install(self, plugin_id):
        """安装插件"""
        if plugin_id in self.state.installed_plugins:
            return False, "插件已安装"
        
        plugin = self.ALL_PLUGINS.get(plugin_id)
        if not plugin:
            return False, "未知插件"
        
        new_capacity = self.get_used_capacity() + plugin['capacity']
        if new_capacity > self.state.get_capacity():
            return False, f"协议容量不足 (需要{plugin['capacity']})"
        
        self.state.installed_plugins.append(plugin_id)
        return True, f"已安装 {plugin['name']}"
    
    def uninstall(self, plugin_id):
        """卸载插件"""
        if plugin_id not in self.state.installed_plugins:
            return False, "插件未安装"
        self.state.installed_plugins.remove(plugin_id)
        plugin = self.ALL_PLUGINS.get(plugin_id, {})
        return True, f"已卸载 {plugin.get('name', plugin_id)}"
    
    def buy(self, plugin_id):
        """购买插件（如果尚未拥有）"""
        if plugin_id in self.state.installed_plugins:
            return False, "插件已安装，无需购买"
        
        plugin = self.ALL_PLUGINS.get(plugin_id)
        if not plugin:
            return False, "未知插件"
        
        if plugin['default']:
            return False, "基础插件无需购买"
        
        cost = plugin['cost']
        if self.state.pp < cost:
            return False, f"PP不足，需要 {cost} PP"
        
        self.state.pp -= cost
        self.state.shopped_plugins.append(plugin_id)
        return True, f"已购买 {plugin['name']}"
    
    def can_buy(self, plugin_id):
        """检查是否可以购买"""
        if plugin_id in self.state.installed_plugins:
            return False, "已拥有"
        plugin = self.ALL_PLUGINS.get(plugin_id)
        if not plugin:
            return False, "未知插件"
        if plugin['default']:
            return False, "基础插件"
        return self.state.pp >= plugin['cost'], f"需要 {plugin['cost']} PP"