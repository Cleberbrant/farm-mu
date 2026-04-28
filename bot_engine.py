import time
import threading
import json
import os
import pydirectinput
import pyautogui
from vision import Vision

class BotEngine:
    def __init__(self, ui_callback=None):
        self.running = False
        self.vision = Vision()
        self.ui_callback = ui_callback
        
        self.config = {
            "dungeon_lvl": 30,
            "arena_lvl": 100,
            "fail_safe_sec": 60
        }
        
        # State machine
        self.state = "INIT"
        self.last_level = -1
        self.last_level_time = time.time()
        
    def start(self, config):
        self.config = config
        self.running = True
        self.state = "INIT"
        self.last_level = -1
        self.last_level_time = time.time()
        self.thread = threading.Thread(target=self._bot_loop, daemon=True)
        self.thread.start()
        
    def stop(self):
        self.running = False
        
    def update_ui(self, msg, level=None):
        if self.ui_callback:
            self.ui_callback(msg, level)
            
    def _bot_loop(self):
        self.update_ui("Iniciando Bot...")
        
        while self.running:
            try:
                # 1. Read the level
                level = self.vision.read_level()
                if level != -1:
                    if level != self.last_level:
                        self.last_level = level
                        self.last_level_time = time.time()
                        
                    self.update_ui(f"Lendo XP/Level...", level)
                    
                    # 2. Check Map Transitions
                    self._check_transitions(level)
                    
                    # 3. Check Fail-safe (stuck)
                    if time.time() - self.last_level_time > int(self.config['fail_safe_sec']):
                        self.update_ui("FALHA DETECTADA! Tentando recuperar...", level)
                        self._recover(level)
                        self.last_level_time = time.time()
                else:
                    # Could not read level. Maybe C menu is closed?
                    # Let's try to open it
                    self.update_ui("Não consegui ler o Nível. Tentando abrir menu 'C'...", self.last_level if self.last_level != -1 else "N/A")
                    pydirectinput.press('c')
                    time.time() # just for sleep next
            except Exception as e:
                print(f"Erro no loop do bot: {e}")
                
            # Wait a bit before next read
            time.sleep(2)
            
    def _check_transitions(self, level):
        """ Checks if we need to change map based on current level """
        
        dungeon_req = int(self.config['dungeon_lvl'])
        arena_req = int(self.config['arena_lvl'])
        
        # Determine target map based on level
        target_map = "lorencia"
        if level >= arena_req:
            target_map = "arena"
        elif level >= dungeon_req:
            target_map = "dungeon"
            
        # If we are in INIT state, we just booted up
        if self.state == "INIT":
            self.state = f"FARMING_{target_map.upper()}"
            self.update_ui(f"Estado Inicial -> {self.state}", level)
            needs_tp = (target_map != "lorencia") # Só não teleporta se iniciou em Lorencia
            self._go_to_map_and_spot(target_map, teleport=needs_tp)
            
        # If we are farming in a lower map and just reached the requirement for a higher one
        elif self.state == "FARMING_LORENCIA" and level >= dungeon_req:
            self.state = "FARMING_DUNGEON"
            self.update_ui(f"Mudando de Mapa: -> Dungeon", level)
            self._go_to_map_and_spot("dungeon", teleport=True)
            
        elif self.state == "FARMING_DUNGEON" and level >= arena_req:
            self.state = "FARMING_ARENA"
            self.update_ui(f"Mudando de Mapa: -> Arena", level)
            self._go_to_map_and_spot("arena", teleport=True)
            
        # If we are farming Arena and suddenly our level is < dungeon (Reset occurred)
        elif self.state == "FARMING_ARENA" and level < dungeon_req:
            self.state = "FARMING_LORENCIA"
            self.update_ui("Reset Detectado! Retornando para Lorencia...", level)
            self._go_to_map_and_spot("lorencia", teleport=False) # Nasce na cidade, sem TP
            
        # If recovering from stuck state
        elif self.state == "RECOVERING":
            self.state = f"FARMING_{target_map.upper()}"
            self.update_ui("Recuperando posição...", level)
            needs_tp = (target_map != "lorencia")
            self._go_to_map_and_spot(target_map, teleport=needs_tp) 
            
    def _go_to_map_and_spot(self, map_name, teleport=True):
        self.update_ui(f"Navegando para {map_name}...", self.last_level)
        
        # Foca a janela do jogo para garantir que vai receber o teclado
        self._focus_game()
        
        route_file = f"routes/{map_name}.json"
        if not os.path.exists(route_file):
            self.update_ui(f"Aviso: Rota '{map_name}.json' não encontrada!", self.last_level)
            return
            
        if teleport:
            # 1. Abre o menu de mapa (M) para o bot poder clicar no destino
            # Em alguns jogos precisa segurar a tecla por uns milisegundos
            pydirectinput.keyDown('m')
            time.sleep(0.1)
            pydirectinput.keyUp('m')
            time.sleep(1) # Aguarda o menu abrir
            
        # 2. Executa a rota
        self.update_ui(f"Executando rota: {map_name}...", self.last_level)
        self._play_route(route_file)
            
        # 3. A rota termina com o helper ativado
        self.update_ui(f"Helper ativado via rota gravada.", self.last_level)
        
    def _play_route(self, filename):
        with open(filename, "r") as f:
            route = json.load(f)
            
        for point in route:
            if not self.running:
                break
                
            delay = point.get("delay_before_click", 0)
            if delay > 0:
                time.sleep(delay)
                
            x, y = point["x"], point["y"]
            
            # Using pydirectinput for games
            pydirectinput.moveTo(x, y)
            pydirectinput.click()
            
    def _recover(self, level):
        """ Recover from stuck state """
        self.state = "RECOVERING"
        self.update_ui("Iniciando rotina de escape...", level)
        
    def _focus_game(self):
        import pygetwindow as gw
        try:
            windows = gw.getWindowsWithTitle("MEGAMU")
            if windows:
                w = windows[0]
                if w.isMinimized:
                    w.restore()
                w.activate()
                time.sleep(0.5)
        except Exception as e:
            print(f"Aviso ao tentar focar a janela: {e}")
