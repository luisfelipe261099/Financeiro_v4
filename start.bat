@echo off
setlocal enabledelayedexpansion

echo ==================================================
echo         SISTEMA AUTONOMO V4.2 - ECOSSISTEMA
echo ==================================================

:: Check for python
python --version >nul 2>&1
if !errorlevel! neq 0 (
    echo [ERRO] Python nao encontrado no PATH.
    pause
    exit /b
)

:: Check for node/npm
npm --version >nul 2>&1
if !errorlevel! neq 0 (
    echo [ERRO] NPM nao encontrado no PATH.
    pause
    exit /b
)

echo [1/3] Configurando Ambiente Backend...
if not exist venv (
    python -m venv venv
)
call venv\Scripts\activate
pip install -r requirements.txt python-jose[cryptography] passlib[bcrypt] sqlalchemy

echo [2/3] Configurando Ambiente Frontend...
cd web
if not exist node_modules (
    call npm install
)

echo [3/3] Iniciando Ecossistema...
start cmd /k "title API V4.2 && ..\venv\Scripts\activate && python ..\api\main.py"
start cmd /k "title WEB V4.2 && npm run dev"

echo.
echo ==================================================
echo   SISTEMA PRONTO PARA USO!
echo   API: http://localhost:8000/docs
echo   WEB: http://localhost:5173
echo ==================================================
echo.
echo Pressione qualquer tecla para encerrar este script...
pause >nul
