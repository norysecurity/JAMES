import sys, os
import asyncio
import threading
from Core.Orchestrator import JamesOrchestrator
from Core.WebServer import app, start_server, process_and_broadcast
import uvicorn

# JAMES GLOBAL V2.8 - Jarvis Elite (Ponte de Ferro)
# FOCO: Unificação definitiva do loop de eventos para Voz e Web.

async def main_async():
    print("=" * 60)
    print("  JAMES GLOBAL V2.8 - JARVIS ONLINE (ESTABILIZADO)")
    print("=" * 60)
    
    # 1. Instancia o Orquestrador
    james = JamesOrchestrator()
    
    # Captura o loop atual para ser usado pelas threads (Whisper)
    loop = asyncio.get_running_loop()
    
    # 2. Ponte de Voz -> Web Dashboard
    def voice_input_callback(text):
        if len(text) > 4:
            print(f"[VOICE] Ouvindo: {text}")
            # Agenda a execução no loop principal do Jarvis de forma segura
            loop.call_soon_threadsafe(
                lambda: asyncio.create_task(process_and_broadcast(text))
            )

    james.voice.start_background_listening(voice_input_callback)
    
    print("[OK] Jarvis ouvindo em background...")
    print("[OK] Dashboard sendo iniciado...")

    # 3. Inicia o Servidor Web (Uvicorn) dentro do MASMO loop
    config = uvicorn.Config(app, host="127.0.0.1", port=8000, log_level="error")
    server = uvicorn.Server(config)
    
    # Roda o servidor web como uma tarefa assíncrona
    await server.serve()

def main():
    try:
        # PONTO DE ENTRADA UNICO V2.8
        asyncio.run(main_async())
    except KeyboardInterrupt:
        print("\n[DESLIGANDO] James encerrado pelo usuário.")
        os._exit(0)
    except Exception as e:
        print(f"\n[ERRO FATAL] {e}")
        os._exit(1)

if __name__ == "__main__":
    main()
