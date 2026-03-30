import asyncio
import aiohttp
import subprocess
import json
from pathlib import Path

# JAMES GLOBAL - Modules/Mobile/MobileBridge.py
# Modulo de controle e monitoramento de dispositivos moveis.
# ANDROID: ADB (USB/Wi-Fi local) + Webhook via Tasker/Join (remoto, 4G)
# IPHONE: Integrado via automacoes de Atalhos Apple + bridge HTTP local

class MobileBridge:
    def __init__(self):
        self.adb_path = "adb"  # Assume adb no PATH; ajuste se necessario
        print("[MOBILE] Modulo de controle mobile inicializado.")

    # ---- ANDROID VIA ADB ----

    def _run_adb(self, command: str) -> str:
        """Executa um comando ADB e retorna o resultado."""
        try:
            result = subprocess.run(
                f"{self.adb_path} {command}",
                shell=True, capture_output=True, text=True, timeout=10
            )
            return result.stdout.strip() or result.stderr.strip()
        except Exception as e:
            return f"Erro ADB: {e}"

    def list_android_devices(self) -> list:
        """Lista dispositivos Android conectados (USB ou Wi-Fi)."""
        output = self._run_adb("devices")
        lines = output.strip().split("\n")[1:]
        devices = [l.split("\t")[0] for l in lines if "device" in l]
        return devices

    def send_sms(self, number: str, message: str) -> str:
        """Envia SMS via Android conectado."""
        cmd = f'shell am start -a android.intent.action.SENDTO -d sms:{number} --es sms_body "{message}" --ez exit_on_sent true'
        return self._run_adb(cmd)

    def take_screenshot_android(self, save_path: str = "C:/James/Logs/android_screen.png") -> str:
        """Tira screenshot do Android e salva no PC."""
        self._run_adb("shell screencap -p /sdcard/james_screen.png")
        result = self._run_adb(f"pull /sdcard/james_screen.png {save_path}")
        return save_path if "pulled" in result else f"Erro: {result}"

    def open_app_android(self, package: str) -> str:
        """Abre um app no Android pelo package name (ex: com.whatsapp)."""
        return self._run_adb(f"shell monkey -p {package} -c android.intent.category.LAUNCHER 1")

    def connect_wifi_adb(self, ip: str, port: int = 5555) -> str:
        """Conecta ao Android via Wi-Fi (sem cabo USB)."""
        result = self._run_adb(f"connect {ip}:{port}")
        return result

    # ---- WEBHOOK REMOTO (TASKER / JOIN) ----

    async def send_webhook(self, url: str, payload: dict) -> dict:
        """
        Envia um comando para o celular via Webhook (funciona via 4G).
        Configure o Tasker (Android) ou Atalhos (iPhone) para receber.
        """
        async with aiohttp.ClientSession() as session:
            async with session.post(url, json=payload) as resp:
                return await resp.json()

    async def send_remote_command(self, join_api_key: str, device_id: str, command: str) -> dict:
        """
        Envia um comando remoto via API Join para o celular em qualquer lugar (4G/5G).
        Requer o app Join instalado no Android.
        Ex: command = "triggerShortcut" para acionar um atalho do Tasker
        """
        url = f"https://joinjoaomgcd.appspot.com/_ah/api/messaging/v1/sendPush"
        payload = {
            "apikey": join_api_key,
            "deviceId": device_id,
            "push": {"text": command}
        }
        return await self.send_webhook(url, payload)

    # ---- IPHONE VIA HTTP LOCAL ----

    async def send_ios_shortcut(self, shortcut_url: str, params: dict = None) -> str:
        """
        Dispara um Atalho (Shortcut) do iPhone via URL scheme.
        Requer que o iPhone esteja na mesma rede Wi-Fi.
        Configure um Atalho no iPhone que escuta por HTTP.
        """
        async with aiohttp.ClientSession() as session:
            try:
                async with session.get(shortcut_url, params=params, timeout=5) as resp:
                    return f"iPhone Shortcut executado: {resp.status}"
            except Exception as e:
                return f"Erro ao comunicar com iPhone: {e}"
