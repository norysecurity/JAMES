import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import asyncio
import re
import base64
from datetime import datetime
from Core.Security import vault
from Core.MemoryEngine import MemoryEngine
from Core.OSHandler import OSHandler
from Core.Voice import VoiceEngine
from Core.Vision import VisionEngine
from Core.VisionMonitor import VisionMonitor
from Core.VisualMarker import VisualMarker
from Modules.Social.WhatsApp import WhatsAppBridge
from Modules.Social.Gmail import GmailBridge
from Modules.Web.WebAgent import WebAgent
from Modules.Mobile.MobileBridge import MobileBridge

# JAMES GLOBAL - Core/Orchestrator.py - Versao V2.7 JARVIS ELITE
# FOCO: Estabilidade de Resposta e Execucao Garantida.

JAMES_SYSTEM_PROMPT = """
AGENTE: JAMES (Jarvis)
Você é um OS-Agent de elite. Você CONTROLA o PC.
REGRAS DE OURO: 
1. Se o usuário pedir para 'abrir', 'clicar', 'marcar' ou 'digital', gere o comando [OS:...] IMEDIATAMENTE.
2. Não fale nomes de emojis. Use linguagem humana pura.
3. Se você não tiver certeza de algo, use [OS:highlight:...] para encontrar o item na tela.
COMANDOS: [OS:open_app:nome], [OS:type:texto], [OS:highlight:item], [WEB:search:termo].
"""

class JamesOrchestrator:
    def __init__(self):
        print("[JARVIS] Inicializando Cérebro V2.7...")
        self.memory     = MemoryEngine()
        self.os_handler = OSHandler()
        self.voice      = VoiceEngine()
        self.vision     = VisionEngine()
        self.marker     = VisualMarker()
        self.web        = WebAgent()
        
        self.vision_monitor = VisionMonitor(self)
        self.vision_monitor.start(interval_seconds=45)
        
        self.history = []
        self.is_thinking = False
        self.llm_provider = self._init_llm()

    def _init_llm(self):
        qwen_key = vault.get("QWEN_API_KEY")
        if qwen_key:
            from openai import OpenAI
            self.qwen_client = OpenAI(api_key=qwen_key, base_url="https://dashscope-intl.aliyuncs.com/compatible-mode/v1")
            return "qwen"
        return "none"

    async def _call_llm(self, user_input, sys_ctx=""):
        full_sys = JAMES_SYSTEM_PROMPT + sys_ctx
        if self.llm_provider == "qwen":
            msgs = [{"role": "system", "content": full_sys}] + self.history + [{"role": "user", "content": user_input}]
            # Qwen-max para o Jarvis v2.7
            res = self.qwen_client.chat.completions.create(model="qwen-max", messages=msgs)
            content = res.choices[0].message.content
            return content if content else "Entendido, estou processando sua ordem."
        return "Configuração do Jarvis ausente."

    async def _get_point_from_vision(self, item_description):
        img_b64 = await self.vision.capture_b64()
        prompt = f"Me dê as coordenadas X e Y centrais do item '{item_description}' no formato [X, Y]. Resolução 1920x1080. Apenas o formato [X, Y]."
        res = await self.analyze_vision(img_b64, prompt)
        match = re.search(r"\[(\d+),\s*(\d+)\]", res)
        if match: return int(match.group(1)), int(match.group(2))
        return 0, 0

    async def analyze_vision(self, img_b64, question):
        qwen_key = vault.get("QWEN_API_KEY")
        try:
            from openai import OpenAI
            client = OpenAI(api_key=qwen_key, base_url="https://dashscope-intl.aliyuncs.com/compatible-mode/v1")
            response = client.chat.completions.create(
                model="qwen-vl-plus",
                messages=[{"role": "user", "content": [{"type": "text", "text": question}, {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{img_b64}"}}]}]
            )
            return response.choices[0].message.content
        except: return "Falha na visão."

    async def _execute_action(self, tag):
        try:
            parts = tag.strip("[]").split(":", 2)
            mod = parts[0]; act = parts[1] if len(parts)>1 else ""; par = parts[2] if len(parts)>2 else ""
            
            if mod == "OS":
                if act == "highlight":
                    x, y = await self._get_point_from_vision(par)
                    if x > 0: self.marker.highlight(x, y); return f"Marker at {x},{y}"
                if act == "open_app": return self.os_handler.open_app(par)
                if act == "click":
                    c = par.split(":"); return self.os_handler.click(int(c[0]), int(c[1]))
                if act == "type": return self.os_handler.type_text(par)
            if mod == "WEB": return await self.web.search_google(par)
            return "OK."
        except: return "Falha."

    async def process(self, user_input):
        if self.is_thinking: return "..."
        self.is_thinking = True
        
        ctx = f"\nMonitor: {self.vision_monitor.get_context()}"
        mems = self.memory.search(user_input, n_results=2)
        mem_ctx = "\nMemorias: " + " | ".join([m["document"] for m in mems]) if mems else ""
        
        reply = await self._call_llm(user_input, ctx + mem_ctx)
        
        tags = re.findall(r"\[(?:OS|WEB|VISION):[^\]]+\]", reply)
        results = []
        for tag in tags:
            res = await self._execute_action(tag)
            results.append(f"[EXEC]: {res}")
            reply = reply.replace(tag, "")

        log_entry = f"U: {user_input} | J: {reply}"
        self.memory.save(document=log_entry, metadata={"time": str(datetime.now())})
        
        await self.voice.speak_async(reply)
        
        self.history.append({"role": "user", "content": user_input})
        self.history.append({"role": "assistant", "content": reply})
        if len(self.history) > 6: self.history.pop(0)

        self.is_thinking = False
        return reply.strip() + ("\n\n" + "\n".join(results) if results else "")
