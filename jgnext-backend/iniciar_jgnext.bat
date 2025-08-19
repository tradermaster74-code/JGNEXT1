@echo off
echo Iniciando ambiente JGNEXT...

REM Verificar se o Python está instalado
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERRO: Python não encontrado. Por favor, instale o Python 3.6 ou superior.
    pause
    exit /b 1
)

REM Instalar dependências necessárias
echo Instalando dependências...
pip install flask flask-cors

REM Iniciar servidor API em uma nova janela
echo Iniciando servidor API...
start cmd /k "cd /d C:\Projeto JGNEXT3\jgnext-backend && python chat_api.py"

REM Iniciar servidor HTTP para a interface em uma nova janela
echo Iniciando servidor web...
start cmd /k "cd /d C:\Projeto JGNEXT3\jgnext-backend && python -m http.server 8080"

REM Abrir navegador
echo Abrindo navegador...
timeout /t 3 >nul
start http://localhost:8080/cockpit_dashboard_v3.html

echo.
echo Ambiente JGNEXT iniciado!
echo.
echo Para acessar o dashboard: http://localhost:8080/cockpit_dashboard_v3.html
echo.
echo Para encerrar os servidores, feche as janelas de comando.
echo.

pause
