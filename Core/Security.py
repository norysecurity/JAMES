import os
from dotenv import load_dotenv
from pathlib import Path

# JAMES GLOBAL - Core/Security.py
# Cofre de seguranca. Guarda todas as chaves de API.
# O modulo JamesCoder NAO tem acesso direto a este arquivo.

class SecurityVault:
    def __init__(self, env_path=None):
        # Suporta .env relativo (para desenvolvimento) ou absoluto (producao)
        if env_path is None:
            env_path = Path(__file__).parent.parent / "Dev" / ".env"
        self.env_path = Path(env_path)
        if not self.env_path.exists():
            self._create_env_template()
        load_dotenv(dotenv_path=self.env_path)
        self._keys = {
            "QWEN_API_KEY":    os.getenv("QWEN_API_KEY", ""),
            "CLAUDE_API_KEY":  os.getenv("CLAUDE_API_KEY", ""),
            "GEMINI_API_KEY":  os.getenv("GEMINI_API_KEY", ""),
            "GOOGLE_API_CRED": os.getenv("GOOGLE_API_CREDENTIALS", ""),
            "WHATSAPP_SESSION": os.getenv("WHATSAPP_SESSION", ""),
            "HOME_ASSISTANT":  os.getenv("HOME_ASSISTANT_KEY", ""),
        }

    def _create_env_template(self):
        template = (
            "# James Global - Cofre de Chaves\n"
            "# NAO compartilhe este arquivo!\n\n"
            "CLAUDE_API_KEY=sua_chave_aqui\n"
            "GOOGLE_API_CREDENTIALS=./credentials.json\n"
            "WHATSAPP_SESSION=./whatsapp_session\n"
            "HOME_ASSISTANT_KEY=sua_chave_aqui\n"
        )
        self.env_path.parent.mkdir(parents=True, exist_ok=True)
        self.env_path.write_text(template, encoding="utf-8")
        print(f"[SECURITY] .env criado em: {self.env_path}")
        print("[SECURITY] Preencha o arquivo .env com suas chaves antes de iniciar o James.")

    def get(self, name: str) -> str:
        """Retorna a chave solicitada de forma segura."""
        val = self._keys.get(name, "")
        if not val:
            print(f"[SECURITY WARNING] Chave '{name}' nao encontrada no .env")
        return val

# Instancia global do cofre - importada pelos outros modulos
vault = SecurityVault()
