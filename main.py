# main.py
import pygame
import sys
import random
import math
from constants import MAIN_MENU, BATTLE
from game_state import GameState
from interpreter_upgrade import InterpreterUpgrade
from plugin_upgrade import PluginUpgrade
from plugin_manager import PluginManager
from battle import BattleSystem
from ui import UI

class CodeDuel:
    def __init__(self):
        pygame.init()

        # 获取显示器信息
        info = pygame.display.Info()
        self.width = info.current_w
        self.height = info.current_h
        
        # 无边框窗口
        self.screen = pygame.display.set_mode((self.width, self.height), pygame.NOFRAME)
        pygame.display.set_caption("Code Duel")

        self.clock = pygame.time.Clock()
        self.running = True
        
        # 初始化游戏状态
        self.state = GameState()
        
        # 尝试加载存档
        self.state.load()
        
        # 初始化管理器
        self.interpreter_upgrade = InterpreterUpgrade(self.state)
        self.plugin_upgrade = PluginUpgrade(self.state)
        self.plugin_manager = PluginManager(self.state)
        self.battle = BattleSystem(self.state, self.plugin_upgrade)
        
        # 初始化UI
        self.ui = UI(self.screen, self.width, self.height, self.state, 
                     self.plugin_upgrade, self.plugin_manager, 
                     self.interpreter_upgrade, self.battle)
    
    def run(self):
        """主循环"""
        while self.running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        self.running = False
                    else:
                        self.ui.handle_text_input(event)
                
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 4 or event.button == 5:  # 滚轮
                        self.ui.handle_scroll(event)
                    elif event.button == 1:  # 左键
                        self.ui.handle_click(event.pos)
            
            self.ui.draw()
            self.clock.tick(60)
        
        # 保存存档
        self.state.save()
        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    game = CodeDuel()
    game.run()