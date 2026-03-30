from playwright.async_api import async_playwright
import asyncio
from Core.Security import vault

# JAMES GLOBAL - Modules/Social/WhatsApp.py
# Modulo de integracao com WhatsApp Web.
# Usa Playwright (navegador invisivel) para enviar e receber mensagens.
# Na primeira execucao, um QR Code sera exibido para escanear uma vez.

class WhatsAppBridge:
    def __init__(self):
        self.session_path = "C:/James/Dev/whatsapp_session"
        self.browser = None
        self.page = None
        print("[WHATSAPP] Modulo de WhatsApp inicializado.")

    async def _init_browser(self):
        """Inicializa o navegador Playwright com sessao persistente."""
        playwright = await async_playwright().start()
        # Usa Chromium com o perfil salvo para nao pedir QR toda vez
        self.browser = await playwright.chromium.launch_persistent_context(
            user_data_dir=self.session_path,
            headless=False,  # False para exibir o QR Code na primeira vez
            args=["--no-sandbox"]
        )
        self.page = self.browser.pages[0] if self.browser.pages else await self.browser.new_page()
        await self.page.goto("https://web.whatsapp.com")
        print("[WHATSAPP] Abriu o WhatsApp Web. Se for a primeira vez, escaneie o QR Code.")
        # Aguarda o WhatsApp carregar (espera o elemento de busca aparecer)
        await self.page.wait_for_selector("div[data-tab='3']", timeout=60000)
        print("[WHATSAPP] Conectado com sucesso.")

    async def send_message(self, contact: str, message: str) -> bool:
        """
        Envia uma mensagem para um contato pelo nome.
        - contact: nome do contato exatamente como aparece no WhatsApp
        - message: texto da mensagem
        """
        if not self.page:
            await self._init_browser()

        print(f"[WHATSAPP] Enviando para '{contact}': {message}")
        # Clica na barra de busca
        search = await self.page.query_selector("div[data-tab='3']")
        await search.click()
        await self.page.keyboard.type(contact)
        await asyncio.sleep(2)
        # Clica no primeiro resultado
        first_result = await self.page.query_selector("div[data-testid='cell-frame-title']")
        if first_result:
            await first_result.click()
            await asyncio.sleep(1)
            # Digita e envia a mensagem
            msg_box = await self.page.query_selector("div[data-tab='10']")
            await msg_box.click()
            await self.page.keyboard.type(message)
            await self.page.keyboard.press("Enter")
            return True
        else:
            print(f"[WHATSAPP] Contato '{contact}' nao encontrado.")
            return False

    async def close(self):
        """Fecha o navegador do WhatsApp."""
        if self.browser:
            await self.browser.close()
