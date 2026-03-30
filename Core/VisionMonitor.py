import threading
import time
import asyncio
from datetime import datetime

# JAMES GLOBAL - Core/VisionMonitor.py
# Modulo de Consciencia Contextual. James monitora a tela para saber o que voce faz.

class VisionMonitor:
    def __init__(self, orchestrator):
        self.orchestrator = orchestrator
        self.current_context = "Iniciando monitoramento..."
        self.is_running = False
        self._thread = None
        print("[MONITOR] Ciclo de consciencia ativado.")

    def start(self, interval_seconds: int = 60):
        self.is_running = True
        self._thread = threading.Thread(target=self._run_loop, args=(interval_seconds,), daemon=True)
        self._thread.start()

    def _run_loop(self, interval):
        while self.is_running:
            try:
                # Captura e analisa a tela de forma silenciosa
                img = self.orchestrator.vision.capture_screen()
                if img:
                    img_b64 = self.orchestrator.vision.image_to_base64(img)
                    
                    # Cria um loop async para rodar no thread
                    loop = asyncio.new_event_loop()
                    asyncio.set_event_loop(loop)
                    
                    # Pergunta simples para atualizar contexto
                    ctx = loop.run_until_complete(
                        self.orchestrator.analyze_vision(
                            img_b64, 
                            "Em 10 palavras, o que o usuario esta fazendo agora exatamente?"
                        )
                    )
                    
                    self.current_context = ctx
                    print(f"[MONITOR] Contexto Atualizado: {ctx}")
                    
                    # Salva na memoria como observacao do sistema
                    self.orchestrator.memory.save(
                        document=f"Observacao do Sistema: {ctx}",
                        metadata={"type": "monitor", "time": str(datetime.now())}
                    )
                    
            except Exception as e:
                print(f"[MONITOR ERROR] {e}")
            
            time.sleep(interval)

    def stop(self):
        self.is_running = False
        if self._thread:
            self._thread.join(timeout=1)

    def get_context(self):
        return self.current_context
