import whisper
import sounddevice as sd
import numpy as np
import queue
import threading
import asyncio
import os
import re
import edge_tts
from pathlib import Path

# JAMES GLOBAL - Core/Voice.py - Versao V2.8 JARVIS ELITE
# FOCO: Limpeza de 'Gibberish' e Sincronia de Audio Neural.

class VoiceEngine:
    def __init__(self):
        print("[VOICE] Carregando Whisper (Base)...")
        # Força o modelo base pronto para PT-BR
        self.whisper_model = whisper.load_model("base")
        
        self.audio_queue = queue.Queue()
        self.sample_rate = 16000
        self.is_listening = False
        self._stop_event = threading.Event()
        self.last_volume = 0.0
        
        self.voice_out_path = Path(os.path.abspath("Web/james_voice.mp3"))
        self.voice_out_path.parent.mkdir(exist_ok=True)
        
        print("[VOICE] Jarvis (Estabilizado V2.8) Pronto.")

    def _audio_callback(self, indata, frames, time, status):
        if self.is_listening:
            # Volume normalizado para o visualizer
            v = np.linalg.norm(indata) * 35
            self.last_volume = v
            self.audio_queue.put(indata.copy())

    def start_background_listening(self, callback_fn):
        self.is_listening = True
        self._stop_event.clear()
        threading.Thread(target=self._processing_loop, args=(callback_fn,), daemon=True).start()
        
        try:
            self.stream = sd.InputStream(
                samplerate=self.sample_rate,
                channels=1,
                callback=self._audio_callback,
                blocksize=int(self.sample_rate * 2) # Buffer de 2 segundos
            )
            self.stream.start()
        except Exception as e:
            print(f"[VOICE ERROR] Mic: {e}")

    def _processing_loop(self, callback_fn):
        while not self._stop_event.is_set():
            try:
                audio_chunk = self.audio_queue.get(timeout=1.0)
                # THRESHOLD V2.8: Ajustado para 0.15 (menos sensivel a ruido de fundo)
                if self.last_volume < 0.15: continue 

                audio_flat = audio_chunk.flatten()
                
                # TRANSCRIÇÃO V2.8: Força PT para evitar '320 esfor theology'
                # Adicionado filtros de confiança para evitar alucinações de ruído
                result = self.whisper_model.transcribe(
                    audio_flat, 
                    language="pt", 
                    fp16=False,
                    no_speech_threshold=0.6 # Ignora se tiver alta chance de ser silêncio/ruído
                )
                text = result["text"].strip()
                
                # Filtro de palavras 'fantasmas' e lixo comum do Whisper
                bad_patterns = ["obrigado", "you", "tchau", "...", "A니다", "legenda", "subtitle"]
                if len(text) > 4 and not any(bad in text.lower() for bad in bad_patterns):
                    # Se não for só lixo, envia para o Orquestrador
                    callback_fn(text)
            except: continue

    def clean_text_for_speech(self, text):
        if not text: return ""
        text = re.sub(r"\[.*?:.*?\]", "", text)
        text = re.sub(r'[\u2600-\u27BF]|[\u1f300-\u1f64f]|[\u1f680-\u1f6ff]', '', text)
        text = re.sub(r'\([a-zA-Z\s]+\)', '', text)
        return text.strip()

    async def speak_async(self, text):
        """Gera o MP3 de voz neural para o Dashboard."""
        clean_text = self.clean_text_for_speech(text)
        if not clean_text or len(clean_text) < 2: return False
        
        print(f"[VOICE] Neural Output: {clean_text[:50]}...")
        try:
            communicate = edge_tts.Communicate(clean_text, "pt-BR-AntonioNeural")
            await communicate.save(str(self.voice_out_path))
            return True
        except Exception as e:
            print(f"[VOICE ERROR] Edge-TTS: {e}")
            return False

    def stop_listening(self):
        self.is_listening = False
        self._stop_event.set()
        if hasattr(self, 'stream'): self.stream.stop()
