# Code Duel

![Python](https://img.shields.io/badge/Python-3.7+-blue.svg)
![Pygame](https://img.shields.io/badge/Pygame-2.5.0-green.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

**用代码战斗的回合制编程游戏**

不是点技能图标，而是**真正写 Python 代码**来决定每一回合的行动。变量、条件判断、循环 — 你的代码就是你的武器。


## 🎮 玩法简介

每回合你需要在代码编辑器中编写 Python 代码，调用各种指令来攻击敌人、治疗自己、施加状态。

**示例代码：**
```python
# 智能治疗 + 优先击杀残血
if player.hp < 30:
    heal(15)
else:
    for i in range(enemies_count):
        if enemies[i].hp < 20:
            execute(i, 15)
```


## ⚔️ 可用指令

| 指令 | 效果 |
|------|------|
| `damage(idx, val)` | 对第 idx 个敌人造成伤害 |
| `damage_all(val)` | 对所有敌人造成伤害（衰减） |
| `execute(idx, threshold%)` | 斩杀（血量低于阈值直接击杀） |
| `poison(idx, turns)` | 使敌人中毒 |
| `broken_bomb()` | 损坏炸药（赌狗专用） |
| `shield(val)` | 获得护盾 |
| `counter(val)` | 反击姿态 |
| `heal(val)` | 治疗自己 |
| `regen(val)` | 获得自愈效果 |

## 📊 可用变量

| 变量 | 说明 |
|------|------|
| `player.hp` / `player.max_hp` / `player.shield` | 玩家状态 |
| `enemies_count` | 剩余敌人数 |
| `enemies[i].hp` / `.max_hp` / `.shield` | 敌人状态 |
| `enemies[i].type` | 敌人类型 (`'boss'`/`'mage'`/`'crawler'`) |
| `enemies[i].is_boss` | 是否为 BOSS |

## 🛠️ 内置函数

- `len()`, `range()`, `min()`, `max()`, `sum()` — Python 原生支持
- `print(msg)` — 输出调试信息到战斗日志

## 🚀 安装与运行

### 依赖
```bash
pip install pygame
```

### 运行
```bash
python main.py
```

## 🎮 操作说明

| 按键 | 功能 |
|------|------|
| `ESC` | 退出游戏 |
| `Enter` | 提交代码 |
| `Shift+Enter` | 换行 |
| `鼠标滚轮` | 滚动文档/日志 |

## 📁 文件结构

```
code_duel/
├── main.py                 # 主入口
├── constants.py            # 常量定义
├── game_state.py           # 游戏状态 + 存档加密
├── battle.py               # 战斗系统 + 指令执行
├── ui.py                   # UI 界面
├── interpreter_upgrade.py  # 解释器升级
├── plugin_upgrade.py       # 插件升级
├── plugin_manager.py       # 插件管理
├── font.ttf                # 字体文件
└── save.json               # 存档文件
```

## 🔧 存档加密

使用 SHA256 校验，防止玩家随手修改存档。校验失败时会弹窗询问：
- **继续**：加载修改后的数据（允许作弊）
- **清空**：重置为初始状态