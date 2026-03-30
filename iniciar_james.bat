@echo off
:: James Global - Inicializador Jarvis V2.5 Elite
:: Solicita Privilegios de Administrador e Limpa Portas Corrompidas

:: Verifica se ja e Admin
net session >nul 2>&1
if %errorLevel% == 0 (
    echo [ADMIN] Permissoes confirmadas.
) else (
    echo [ADMIN] Solicitando privilegios de administrador...
    powershell -Command "Start-Process '%~f0' -Verb RunAs"
    exit /b
)

:: Vai para a pasta do projeto
cd /d "%~dp0"
set PYTHONPATH=%~dp0

:: LIMPEZA DE PORTAS (Anti-Bug V2.5)
:: Mata qualquer processo travado na porta 8000 (FastAPI) para evitar ERRO 10048
echo [SISTEMA] Limpando sessoes anteriores na porta 8000...
powershell -Command "Stop-Process -Id (Get-NetTCPConnection -LocalPort 8000 -ErrorAction SilentlyContinue).OwningProcess -Force -ErrorAction SilentlyContinue"

cls
echo ============================================================
echo.
echo     [+] JAMES GLOBAL - Dashboard Jarvis V2.5 (Admin)
echo.
echo     Status:  SISTEMA JARVIS INICIADO COM CONTROLE TOTAL
echo.
echo ============================================================

:: Inicia o James V2.5
python james_main.py
pause
