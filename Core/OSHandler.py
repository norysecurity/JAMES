import subprocess
import psutil
import pyautogui
import webbrowser
import os
import shutil
from pathlib import Path
import win32com.client
import time

# JAMES GLOBAL - Core/OSHandler.py - Versao V2.5
# Modulo de controle do sistema operacional com busca inteligente.

class OSHandler:
    def __init__(self):
        print("[OS] Modulo de controle do SO inicializado.")
        pyautogui.FAILSAFE = True
        pyautogui.PAUSE = 0.2
        self.shell = win32com.client.Dispatch("WScript.Shell")

    def _resolve_lnk(self, lnk_path):
        """Resolve o caminho real de um atalho do Windows (.lnk)."""
        try:
            shortcut = self.shell.CreateShortcut(str(lnk_path))
            return shortcut.TargetPath
        except:
            return None

    def find_app_path(self, app_name: str):
        """Busca o caminho de um aplicativo no Desktop e Menu Iniciar."""
        search_paths = [
            Path(os.environ["USERPROFILE"]) / "Desktop",
            Path(os.environ["PUBLIC"]) / "Desktop",
            Path(os.environ["APPDATA"]) / "Microsoft/Windows/Start Menu/Programs",
            Path(os.environ["ProgramData"]) / "Microsoft/Windows/Start Menu/Programs"
        ]
        
        app_name = app_name.lower()
        print(f"[OS] Buscando atalho para: {app_name}")
        
        for p in search_paths:
            if not p.exists(): continue
            # Busca recursiva por .lnk
            for lnk in p.rglob("*.lnk"):
                if app_name in lnk.name.lower():
                    target = self._resolve_lnk(lnk)
                    if target and os.path.exists(target):
                        return target
        return None

    def open_app(self, app_name_or_path: str):
        """Abre um programa. Se falhar, tenta buscar atalhos."""
        print(f"[OS] Comando de abertura: {app_name_or_path}")
        
        # 1. Tenta abrir direto (se for path ou comando de sistema)
        try:
            subprocess.Popen(app_name_or_path, shell=True)
            return f"Executando {app_name_or_path}..."
        except:
            pass
            
        # 2. Busca inteligente por atalhos
        path = self.find_app_path(app_name_or_path)
        if path:
            print(f"[OS] Atalho encontrado: {path}")
            try:
                os.startfile(path)
                return f"Localizei e abri o atalho para {app_name_or_path}."
            except Exception as e:
                return f"Erro ao abrir atalho: {e}"
        
        return f"Não encontrei o programa '{app_name_or_path}' no Desktop ou Menu Iniciar."

    def close_app(self, process_name: str):
        """Fecha um processo pelo nome."""
        killed = []
        for proc in psutil.process_iter(["name"]):
            try:
                if process_name.lower() in proc.info["name"].lower():
                    proc.kill()
                    killed.append(proc.info["name"])
            except: continue
        if killed:
            return f"Encerrado: {', '.join(killed)}"
        return f"O processo '{process_name}' não está rodando."

    def list_open_apps(self):
        apps = set()
        for proc in psutil.process_iter(["name", "status"]):
            try:
                if proc.info["status"] == "running":
                    apps.add(proc.info["name"])
            except: continue
        return sorted(list(apps))

    def open_folder(self, path: str):
        if os.path.exists(path):
            os.startfile(path)
            return f"Pasta aberta: {path}"
        return "Pasta não encontrada."

    def click(self, x: int, y: int):
        pyautogui.click(x, y)
        return f"Clique em {x}, {y}"

    def type_text(self, text: str):
        pyautogui.typewrite(text, interval=0.01)
        return "Texto inserido."

    def press_key(self, key: str):
        if "+" in key:
            pyautogui.hotkey(*key.split("+"))
        else:
            pyautogui.press(key)
        return f"Tecla {key} acionada."

    def open_url(self, url: str):
        webbrowser.open(url)
        return f"URL aberta: {url}"

    def search_google(self, query: str):
        url = f"https://www.google.com/search?q={query.replace(' ', '+')}"
        return self.open_url(url)
