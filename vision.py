import pygetwindow as gw
import re
import time

class Vision:
    def __init__(self):
        pass
        
    def read_level(self):
        """
        Lê o nível diretamente do título da janela do jogo.
        O MEGAMU coloca o nível no título, ex: 'Cobgamer (148/56rr) - MEGAMU Sv15'
        """
        try:
            # Procurar janelas que contenham "MEGAMU" no título
            windows = gw.getWindowsWithTitle("MEGAMU")
            if not windows:
                return -1
                
            for w in windows:
                title = w.title
                # Padrão: Nome (Nível/Resetrr)
                match = re.search(r'\((\d+)/\d+rr\)', title)
                if match:
                    return int(match.group(1))
                    
            return -1
        except Exception as e:
            print(f"Erro ao ler título da janela: {e}")
            return -1
            
    def show_debug_vision(self):
        print("Lendo título da janela do jogo...")
        level = self.read_level()
        if level != -1:
            print(f"SUCESSO! Nível extraído perfeitamente do título da janela: {level}")
        else:
            print("FALHA: Não foi possível encontrar a janela do MEGAMU ou o formato do título mudou.")

if __name__ == "__main__":
    v = Vision()
    v.show_debug_vision()
