import asyncio
from fastapi import FastAPI, BackgroundTasks, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
import uvicorn
import os
import json
from pathlib import Path

# JAMES GLOBAL - Core/WebServer.py - Versao V2.8 JARVIS ELITE
# FOCO: Estabilidade de Transmissão e Fluxo de Áudio.

app = FastAPI(title="James Global Dashboard")
orchestrator = None 

WEB_DIR = Path(__file__).parent.parent / "Web"
app.mount("/static", StaticFiles(directory=WEB_DIR), name="static")

class ConnectionManager:
    def __init__(self):
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)

    async def broadcast(self, message: dict):
        for connection in self.active_connections:
            try:
                await connection.send_text(json.dumps(message))
            except: pass

manager = ConnectionManager()

@app.get("/")
async def get_index():
    return FileResponse(WEB_DIR / "index.html")

@app.get("/api/voice")
async def get_voice():
    voice_file = WEB_DIR / "james_voice.mp3"
    if voice_file.exists():
        return FileResponse(voice_file, media_type="audio/mpeg", headers={"Cache-Control": "no-cache"})
    return {"error": "Sem voz gerada."}

@app.websocket("/ws/jarvis")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            if orchestrator:
                try:
                    vol = float(orchestrator.voice.last_volume)
                except: vol = 0.0
                await websocket.send_text(json.dumps({
                    "type": "status",
                    "vol": vol,
                    "thinking": orchestrator.is_thinking,
                    "ctx": orchestrator.vision_monitor.get_context()
                }))
            await asyncio.sleep(0.1) # Status sync mais rapido V2.8
    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except: manager.disconnect(websocket)

class ChatRequest(BaseModel):
    text: str

@app.post("/api/chat")
async def chat_api(request: ChatRequest):
    if orchestrator:
        # Quando voce digita no site, o James responde
        asyncio.create_task(process_and_broadcast(request.text))
    return {"status": "sent"}

async def process_and_broadcast(text):
    """Envia resposta e ordena que o navegador TOQUE o audio."""
    if orchestrator and text:
        try:
            # 1. Eco inicial pro site
            await manager.broadcast({"type": "chat", "who": "user", "text": text})
            
            # 2. James Pensa e Gera o MP3
            response = await orchestrator.process(text)
            
            # 3. Envia o texto da resposta
            await manager.broadcast({"type": "chat", "who": "james", "text": response})
            
            # 4. Sinaliza o navegador para tocar o audio NOVO
            # O timestamp ?t= garante que o navegador ignore o cache do som anterior
            await manager.broadcast({"type": "play_voice", "url": "/api/voice?t=" + str(os.path.getmtime(WEB_DIR / "james_voice.mp3"))})
        except Exception as e:
            print(f"[CEREBRO ERROR] Falha no fluxo: {e}")

def start_server(james_instance, host="127.0.0.1", port=8000):
    global orchestrator
    orchestrator = james_instance
    print(f"[WEB] Dashboard V2.8 Rodando em http://{host}:{port}")
    uvicorn.run(app, host=host, port=port, log_level="error")
