# James Global - Documentação Técnica

## O que é o James?
James é um assistente pessoal bionico de contexto absoluto. Ele vê sua tela, ouve sua voz, lembra de tudo, controla seu PC e seus dispositivos móveis, e age de forma autônoma com personalidade humana.

---

## Estrutura de Pastas

```
james/
├── Core/                    <- Núcleo do sistema
│   ├── Orchestrator.py      <- Sistema nervoso central (roda tudo junto, async)
│   ├── Security.py          <- Cofre de chaves de API (não altere!)
│   ├── MemoryEngine.py      <- Memória semântica de longo prazo (ChromaDB)
│   ├── Voice.py             <- Voz: Whisper (ouve) + Kokoro (fala)
│   ├── Vision.py            <- Visão: captura tela + analisa com Claude Vision
│   └── OSHandler.py         <- Controle total do Windows (apps, arquivos, mouse)
│
├── Modules/                 <- Módulos de integração externa
│   ├── Social/
│   │   ├── WhatsApp.py      <- Envia mensagens via WhatsApp Web (QR Code)
│   │   └── Gmail.py         <- Lê e envia e-mails via Gmail API
│   ├── Mobile/
│   │   └── MobileBridge.py  <- Controla Android (ADB) e iPhone (Atalhos)
│   └── Web/
│       └── WebAgent.py      <- Navega na internet de forma autônoma (Playwright)
│
├── Dev/                     <- Arquivos de configuração e dados
│   ├── .env                 <- Chaves de API (NUNCA compartilhe!)
│   ├── credentials.json     <- Credenciais Google (baixe do Cloud Console)
│   └── memory/             <- Banco de dados vetorial (ChromaDB)
│
├── Logs/                    <- Registros de atividade do James
├── App/                     <- Futuro app mobile para streaming de câmera
├── Docs/                    <- Esta documentação
└── requirements.txt         <- Dependências Python
```

---

## Como Instalar

### 1. Clonar e instalar dependências
```bash
pip install -r requirements.txt
playwright install chromium
```

### 2. Configurar as chaves de API
- Abra o arquivo `Dev/.env` e preencha as chaves.
- Para o Claude: https://console.anthropic.com
- Para o Google/Gmail: https://console.cloud.google.com

### 3. Rodar o James
```bash
# Modo texto (para testes)
python Core/Orchestrator.py text

# Modo voz (produção)
python Core/Orchestrator.py voice
```

---

## Como o James Executa Ações

O James usa "action tags" embutidas na resposta do Claude para executar ações no sistema:

| Tag | O que faz | Exemplo |
|-----|-----------|---------|
| `[OS:open_app:chrome]` | Abre o Chrome | "Abrindo o Chrome..." |
| `[OS:close_app:notepad.exe]` | Fecha o Bloco de Notas | "Fechando..." |
| `[WEB:search:clima hoje]` | Pesquisa no Google | Retorna resultados |
| `[WHATSAPP:Mãe:Estou bem]` | Envia WhatsApp | "Enviado!" |
| `[EMAIL:x@gmail.com:Assunto:Corpo]` | Envia e-mail | "E-mail enviado!" |
| `[VISION:analyze:tem algum erro?]` | Analisa a tela | Descrição visual |
| `[MEMORY:save:anotação]` | Salva na memória | "Memorizado." |

---

## Módulos: Arquitetura Visual

```
    [Você]
      |
      | (voz ou texto)
      v
  [Voice.py] -----> [Orchestrator.py] <------ [Vision.py] (tela)
                          |
                    [Claude 3.5]  <---- [MemoryEngine.py] (memórias)
                          |
              ____________|____________
             |      |     |     |     |
          [OS]  [Web] [WApp] [Gmail] [Mobile]
```

---

## Dicionário de Termos

- **LTM (Long-Term Memory)**: Memória de longo prazo do James via ChromaDB.
- **STT (Speech-to-Text)**: Conversão de voz em texto via Whisper.
- **TTS (Text-to-Speech)**: Conversão de texto em voz via Kokoro.
- **Action Tags**: Comandos que o Claude insere na resposta para o James executar.
- **Playwright**: Navegador automatizado (invisível) para web.
- **ADB**: Android Debug Bridge — comunicação com celulares Android.

---

## Roadmap (Próximas Funcionalidades)

- [ ] Integração com YOLOv8 para visão computacional na rua
- [ ] App mobile (Kivy/Flutter) para streaming de câmera + microfone via 4G
- [ ] Reconhecimento facial (quem está no ambiente)
- [ ] Radar Wi-Fi para detetar presença física sem câmera
- [ ] Home Assistant para automação de casa inteligente
- [ ] Modo multilíngue (James fala em qualquer idioma automaticamente)
