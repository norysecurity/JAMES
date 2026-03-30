@echo off
:: James Global - Script de Instalacao
:: Execute este arquivo como Administrador.
:: Ele instala todas as dependencias necessarias para rodar o James.

echo ============================================
echo   JAMES GLOBAL - Instalacao de Dependencias
echo ============================================
echo.

:: Verifica Python
python --version 2>NUL
if errorlevel 1 (
    echo [ERRO] Python nao encontrado. Instale em https://python.org
    pause
    exit /b 1
)

echo [1/4] Instalando dependencias Python...
pip install -r requirements.txt
if errorlevel 1 (
    echo [ERRO] Falha ao instalar dependencias.
    pause
    exit /b 1
)

echo.
echo [2/4] Instalando navegador Playwright (Chromium)...
playwright install chromium
if errorlevel 1 (
    echo [AVISO] Falha ao instalar Chromium. WhatsApp e Web Agent podem nao funcionar.
)

echo.
echo [3/4] Criando pastas de dados necesarias...
if not exist "Dev\memory" mkdir Dev\memory
if not exist "Logs" mkdir Logs

echo.
echo [4/4] Verificando arquivo .env...
if not exist "Dev\.env" (
    echo [AVISO] Arquivo .env nao encontrado.
    echo         Copie o arquivo Dev\.env e preencha com suas chaves de API.
) else (
    echo [OK] Arquivo .env encontrado.
)

echo.
echo ============================================
echo   Instalacao Concluida!
echo.
echo   Para iniciar o James em modo texto:
echo   python Core\Orchestrator.py text
echo.
echo   Para iniciar em modo voz:
echo   python Core\Orchestrator.py voice
echo ============================================
pause
