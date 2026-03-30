import tkinter as tk
import threading
import time

# JAMES GLOBAL - Core/VisualMarker.py - Versao V2.6 elite
# Sistema de Overlays Jarvis para marcar itens na tela real.

class VisualMarker:
    def __init__(self):
        self.root = None
        self.canvas = None

    def _show_overlay(self, x, y, duration=3, color="red", shape="circle"):
        """Cria uma janela transparente e desenha o marcador."""
        def run_tk():
            self.root = tk.Tk()
            
            # Janela Transparente e Fullscreen
            self.root.overrideredirect(True)
            self.root.attributes("-topmost", True)
            self.root.attributes("-transparentcolor", "white")
            self.root.geometry(f"{self.root.winfo_screenwidth()}x{self.root.winfo_screenheight()}+0+0")
            
            self.canvas = tk.Canvas(self.root, bg="white", highlightthickness=0)
            self.canvas.pack(fill=tk.BOTH, expand=True)
            
            # Desenha o marcador (circulo ou retangulo)
            size = 40
            if shape == "circle":
                self.canvas.create_oval(x-size, y-size, x+size, y+size, outline=color, width=5)
                # Efeito de brilho neon (segundo circulo)
                self.canvas.create_oval(x-size-2, y-size-2, x+size+2, y+size+2, outline=color, width=2, stipple="gray50")
            else:
                self.canvas.create_rectangle(x-size*2, y-size, x+size*2, y+size, outline=color, width=5)

            # Fecha sozinho
            self.root.after(int(duration * 1000), self.root.destroy)
            self.root.mainloop()

        # Roda o Tkinter em thread separada para não travar o James
        threading.Thread(target=run_tk, daemon=True).start()

    def highlight(self, x, y, duration=3, color="#00f2ff"):
        """Destaque no estilo Neon Jarvis."""
        print(f"[VISUAL] Marcando ponto ({x}, {y})")
        self._show_overlay(x, y, duration, color, "circle")

    def highlight_area(self, x, y, duration=3, color="#9d00ff"):
        """Destaque retangular (area)."""
        self._show_overlay(x, y, duration, color, "rect")
