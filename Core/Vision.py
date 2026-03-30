import mss
import base64
import io
from PIL import Image
from Core.Security import vault

# JAMES GLOBAL - Core/Vision.py - Versao Thread-Safe
# Corrigido erro de '_thread._local' ao usar multiplas threads (VisionMonitor).

class VisionEngine:
    def __init__(self):
        # Nao inicializamos o mss globalmente aqui para evitar erros de thread
        print("[VISION] Motor de visao pronto.")

    def capture_screen(self, monitor_index: int = 1) -> Image.Image:
        """Captura o monitor de forma segura para multiplas threads."""
        try:
            # CRIAMOS UMA INSTANCIA MSS PARA CADA CAPTURA (ou por thread)
            # Isso evita o erro: '_thread._local' object has no attribute 'srcdc'
            with mss.mss() as sct:
                monitor = sct.monitors[monitor_index]
                screenshot = sct.grab(monitor)
                img = Image.frombytes("RGB", screenshot.size, screenshot.bgra, "raw", "BGRX")
                return img
        except Exception as e:
            print(f"[VISION ERROR] Falha na captura: {e}")
            return None

    def image_to_base64(self, img: Image.Image, max_width: int = 1024) -> str:
        """Comprime e converte imagem para Base64."""
        if not img: return ""
        if img.width > max_width:
            ratio = max_width / img.width
            new_size = (max_width, int(img.height * ratio))
            img = img.resize(new_size, Image.LANCZOS)

        buffer = io.BytesIO()
        img.save(buffer, format="JPEG", quality=75)
        return base64.b64encode(buffer.getvalue()).decode("utf-8")

    async def analyze_screen(self, question: str, orchestrator=None) -> str:
        """Caputra a tela e aguarda o Orchestrator analisar."""
        if not orchestrator:
            return "Erro: Orchestrator nao configurado na visao."
        
        img = self.capture_screen()
        if not img: return "Nao consegui capturar sua tela."
        
        img_b64 = self.image_to_base64(img)
        result = await orchestrator.analyze_vision(img_b64, question)
        return result
