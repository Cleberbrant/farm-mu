import keyboard
import pyautogui
import json
import time
import os

class RouteMapper:
    def __init__(self):
        self.recording = False
        self.route_points = []
        self.last_time = 0
        
    def start_recording(self):
        self.recording = True
        self.route_points = []
        self.last_time = time.time()
        print("Gravação iniciada! Pressione F8 para adicionar ponto, F9 para salvar.")
        
    def add_point(self):
        if not self.recording:
            return
            
        x, y = pyautogui.position()
        current_time = time.time()
        delay = current_time - self.last_time
        self.last_time = current_time
        
        point = {
            "x": x,
            "y": y,
            "delay_before_click": round(delay, 2)
        }
        self.route_points.append(point)
        print(f"Ponto adicionado: {x}, {y} (delay: {point['delay_before_click']}s)")
        
    def stop_and_save(self, route_name="nova_rota"):
        if not self.recording:
            return
            
        self.recording = False
        
        if not os.path.exists("routes"):
            os.makedirs("routes")
            
        filepath = f"routes/{route_name}.json"
        with open(filepath, "w") as f:
            json.dump(self.route_points, f, indent=4)
            
        print(f"Rota salva em {filepath} com {len(self.route_points)} pontos!")
        return filepath
