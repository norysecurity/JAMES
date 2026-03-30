from playwright.async_api import async_playwright
import asyncio
from Core.Security import vault

# JAMES GLOBAL - Modules/Web/WebAgent.py
# Agente Web Autonomo do James.
# Usa Playwright para navegar em sites, preencher formularios,
# comprar ingressos, pesquisar informacoes, etc - como um humano, mas mais rapido.

class WebAgent:
    def __init__(self):
        self.browser = None
        self.page = None
        print("[WEB] Agente Web inicializado.")

    async def _init(self, headless: bool = True):
        """Inicializa o navegador invisivel (headless)."""
        playwright = await async_playwright().start()
        self.browser = await playwright.chromium.launch(headless=headless)
        self.page = await self.browser.new_page()
        # Define um User-Agent realista para nao ser bloqueado
        await self.page.set_extra_http_headers({
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        })

    async def search_google(self, query: str) -> str:
        """
        Faz uma busca no Google e retorna um resumo dos primeiros resultados.
        O James usa isso para pesquisar qualquer coisa em tempo real.
        """
        if not self.page:
            await self._init()

        await self.page.goto(f"https://www.google.com/search?q={query}")
        await self.page.wait_for_load_state("domcontentloaded")

        # Extrai os snippets dos resultados
        results = await self.page.query_selector_all("div.VwiC3b")
        texts = []
        for r in results[:5]:
            text = await r.inner_text()
            texts.append(text)

        return "\n---\n".join(texts) if texts else "Nenhum resultado encontrado."

    async def get_page_content(self, url: str) -> str:
        """
        Acessa uma URL e retorna o texto principal da pagina.
        Util para ler artigos, documentacoes ou noticias.
        """
        if not self.page:
            await self._init()

        await self.page.goto(url)
        await self.page.wait_for_load_state("domcontentloaded")
        # Pega o texto visivel da pagina
        content = await self.page.evaluate("() => document.body.innerText")
        # Limita para 3000 caracteres para nao sobrecarregar o LLM
        return content[:3000]

    async def fill_form_and_submit(self, url: str, fields: dict, submit_selector: str) -> str:
        """
        Preenche um formulario em qualquer site e envia.
        - url: endereco do formulario
        - fields: dicionario {seletor_CSS: valor}
        - submit_selector: seletor do botao de envio
        Ex: fields = {"#email": "x@gmail.com", "#senha": "123"}
        """
        if not self.page:
            await self._init(headless=False)  # Visivel para formularios sensiveis

        await self.page.goto(url)
        for selector, value in fields.items():
            await self.page.fill(selector, value)
        await self.page.click(submit_selector)
        await asyncio.sleep(2)
        return f"Formulario enviado em {url}"

    async def run_task(self, instructions: str, url: str) -> str:
        """
        Executa uma tarefa complexa em um site a partir de instrucoes em linguagem natural.
        O James interpreta as instrucoes e toma as acoes necessarias.
        [FUTURO] Integrar com modulo de LLM para tomada de decisao visual.
        """
        # Por enquanto, navega ao site e retorna o conteudo para o LLM processar
        content = await self.get_page_content(url)
        return f"Conteudo de {url}:\n{content}\n\nInstrucoes pendentes: {instructions}"

    async def close(self):
        """Fecha o navegador."""
        if self.browser:
            await self.browser.close()
