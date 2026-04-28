import customtkinter as ctk
import keyboard
import threading
from mapper import RouteMapper
from bot_engine import BotEngine

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class BotApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("MEGAMU Auto-Farmer")
        self.geometry("700x500")
        
        self.mapper = RouteMapper()
        self.engine = BotEngine(ui_callback=self.update_dashboard)
        
        # set grid layout 1x2
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)
        
        # create sidebar frame
        self.sidebar_frame = ctk.CTkFrame(self, width=140, corner_radius=0)
        self.sidebar_frame.grid(row=0, column=0, sticky="nsew")
        self.sidebar_frame.grid_rowconfigure(4, weight=1)

        self.logo_label = ctk.CTkLabel(self.sidebar_frame, text="MEGAMU Bot", font=ctk.CTkFont(size=20, weight="bold"))
        self.logo_label.grid(row=0, column=0, padx=20, pady=(20, 10))

        self.sidebar_button_1 = ctk.CTkButton(self.sidebar_frame, text="Dashboard", command=self.show_dashboard)
        self.sidebar_button_1.grid(row=1, column=0, padx=20, pady=10)
        
        self.sidebar_button_2 = ctk.CTkButton(self.sidebar_frame, text="Mapeamento", command=self.show_mapper)
        self.sidebar_button_2.grid(row=2, column=0, padx=20, pady=10)
        
        self.sidebar_button_3 = ctk.CTkButton(self.sidebar_frame, text="Configurações", command=self.show_config)
        self.sidebar_button_3.grid(row=3, column=0, padx=20, pady=10)

        # create frames
        self.dashboard_frame = DashboardFrame(self)
        self.mapper_frame = MapperFrame(self)
        self.config_frame = ConfigFrame(self)
        
        self.show_dashboard()
        
    def hide_all(self):
        self.dashboard_frame.grid_forget()
        self.mapper_frame.grid_forget()
        self.config_frame.grid_forget()
        
    def show_dashboard(self):
        self.hide_all()
        self.dashboard_frame.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)
        
    def show_mapper(self):
        self.hide_all()
        self.mapper_frame.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)
        
    def show_config(self):
        self.hide_all()
        self.config_frame.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)

    def update_dashboard(self, msg, level=None):
        self.dashboard_frame.status_label.configure(text=f"Status: {msg}")
        if level is not None:
            lvl_text = str(level) if level != -1 else "Não Identificado"
            self.dashboard_frame.level_label.configure(text=f"Último Nível Lido: {lvl_text}")

class DashboardFrame(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master)
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)
        
        self.status_label = ctk.CTkLabel(self, text="Status: PARADO", font=ctk.CTkFont(size=24, weight="bold"))
        self.status_label.grid(row=0, column=0, pady=(40, 20))
        
        self.level_label = ctk.CTkLabel(self, text="Último Nível Lido: N/A", font=ctk.CTkFont(size=16))
        self.level_label.grid(row=1, column=0, pady=10)
        
        self.start_btn = ctk.CTkButton(self, text="INICIAR BOT", fg_color="green", hover_color="darkgreen", command=self.start_bot)
        self.start_btn.grid(row=2, column=0, pady=20)
        
        self.stop_btn = ctk.CTkButton(self, text="PARAR BOT", fg_color="red", hover_color="darkred", command=self.stop_bot)
        self.stop_btn.grid(row=3, column=0, pady=10)
        
    def start_bot(self):
        config = {
            "dungeon_lvl": self.master.config_frame.dungeon_lvl.get(),
            "arena_lvl": self.master.config_frame.arena_lvl.get(),
            "fail_safe_sec": self.master.config_frame.fail_safe.get()
        }
        self.master.engine.start(config)
        self.start_btn.configure(state="disabled")
        self.stop_btn.configure(state="normal")
        
    def stop_bot(self):
        self.master.engine.stop()
        self.start_btn.configure(state="normal")
        self.stop_btn.configure(state="disabled")
        self.status_label.configure(text="Status: PARADO")

class MapperFrame(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master)
        self.grid_columnconfigure(0, weight=1)
        
        self.label = ctk.CTkLabel(self, text="Gravador de Rotas", font=ctk.CTkFont(size=20, weight="bold"))
        self.label.grid(row=0, column=0, pady=20, padx=20)
        
        inst = ("Instruções:\n"
                "1. Clique em Iniciar Gravação.\n"
                "2. Vá para o jogo e aperte a tecla F8 onde o mouse estiver posicionado\n"
                "   para salvar o ponto de clique.\n"
                "3. Aperte F9 para finalizar a gravação.")
        self.inst_label = ctk.CTkLabel(self, text=inst, justify="left")
        self.inst_label.grid(row=1, column=0, pady=10)
        
        self.route_name_entry = ctk.CTkEntry(self, placeholder_text="Nome da Rota (ex: lorencia)")
        self.route_name_entry.grid(row=2, column=0, pady=10)
        
        self.start_rec_btn = ctk.CTkButton(self, text="Iniciar Gravação", fg_color="#c87f00", hover_color="#a66a00", command=self.toggle_recording)
        self.start_rec_btn.grid(row=3, column=0, pady=20)
        
        self.status_label = ctk.CTkLabel(self, text="Pontos Gravados: 0")
        self.status_label.grid(row=4, column=0, pady=10)
        
        # Setup hotkeys
        keyboard.on_press_key("F8", self.on_f8)
        keyboard.on_press_key("F9", self.on_f9)
        
    def toggle_recording(self):
        if not self.master.mapper.recording:
            self.master.mapper.start_recording()
            self.start_rec_btn.configure(text="Gravando... (Aperte F9 para parar)", fg_color="red")
            self.status_label.configure(text="Pontos Gravados: 0")
        else:
            self.stop_recording()
            
    def stop_recording(self):
        route_name = self.route_name_entry.get()
        if not route_name:
            route_name = "nova_rota"
        self.master.mapper.stop_and_save(route_name)
        self.start_rec_btn.configure(text="Iniciar Gravação", fg_color="#c87f00")
        self.status_label.configure(text=f"Rota '{route_name}' salva com {len(self.master.mapper.route_points)} pontos!")

    def on_f8(self, e):
        if self.master.mapper.recording:
            self.master.mapper.add_point()
            # Must update UI safely from thread
            self.after(0, lambda: self.status_label.configure(text=f"Pontos Gravados: {len(self.master.mapper.route_points)}"))
            
    def on_f9(self, e):
        if self.master.mapper.recording:
            # Must call stop safely
            self.after(0, self.stop_recording)

class ConfigFrame(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master)
        self.grid_columnconfigure(1, weight=1)
        
        self.label = ctk.CTkLabel(self, text="Configurações do Bot", font=ctk.CTkFont(size=20, weight="bold"))
        self.label.grid(row=0, column=0, pady=20, padx=20, columnspan=2)
        
        ctk.CTkLabel(self, text="Dungeon Nível:").grid(row=1, column=0, padx=20, pady=10, sticky="e")
        self.dungeon_lvl = ctk.CTkEntry(self)
        self.dungeon_lvl.insert(0, "30")
        self.dungeon_lvl.grid(row=1, column=1, padx=20, pady=10, sticky="w")
        
        ctk.CTkLabel(self, text="Arena Nível:").grid(row=2, column=0, padx=20, pady=10, sticky="e")
        self.arena_lvl = ctk.CTkEntry(self)
        self.arena_lvl.insert(0, "100")
        self.arena_lvl.grid(row=2, column=1, padx=20, pady=10, sticky="w")
        
        ctk.CTkLabel(self, text="Tempo Fail-Safe (s):").grid(row=3, column=0, padx=20, pady=10, sticky="e")
        self.fail_safe = ctk.CTkEntry(self)
        self.fail_safe.insert(0, "60")
        self.fail_safe.grid(row=3, column=1, padx=20, pady=10, sticky="w")
        
        self.save_btn = ctk.CTkButton(self, text="Salvar Configurações")
        self.save_btn.grid(row=4, column=0, columnspan=2, pady=30)

if __name__ == "__main__":
    app = BotApp()
    app.mainloop()
