@echo off
echo.
echo ===============================================================
echo            INICIALIZANDO SISTEMA JGNEXT - AMBIENTE REAL
echo ===============================================================
echo.

REM Verificar se o Python está instalado
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERRO] Python não encontrado. Por favor, instale o Python 3.6 ou superior.
    pause
    exit /b 1
)

REM Instalar dependências necessárias
echo [INFO] Instalando dependências...
pip install flask flask-cors requests --quiet

REM Verificar chave da OpenAI
echo [INFO] Verificando configuração da API...
findstr /C:"sk-" "c:\Projeto JGNEXT3\jgnext-backend\chat_ai_backend.py" >nul
if %errorlevel% equ 0 (
    echo [AVISO] Chave da OpenAI não configurada. O sistema funcionará em modo simulação.
    echo [AVISO] Para usar IA real, edite chat_ai_backend.py e adicione sua chave API.
) else (
    echo [INFO] Chave de API detectada.
)

REM Iniciar backend de IA em uma nova janela
echo [INFO] Iniciando servidor de IA...
start cmd /k "title JGNEXT IA Backend && cd /d C:\Projeto JGNEXT3\jgnext-backend && python chat_ai_backend.py"

REM Aguardar para garantir que o backend inicie primeiro
timeout /t 2 >nul

REM Iniciar servidor HTTP para a interface em uma nova janela
echo [INFO] Iniciando servidor web...
start cmd /k "title JGNEXT Interface Web && cd /d C:\Projeto JGNEXT3\jgnext-backend && python -m http.server 8080"

REM Aguardar para garantir que ambos os servidores estejam prontos
echo [INFO] Aguardando serviços iniciarem...
timeout /t 3 >nul

REM Abrir navegador
echo [INFO] Abrindo navegador...
start http://localhost:8080/cockpit_dashboard_v3.html

echo.
echo ===============================================================
echo            SISTEMA JGNEXT INICIADO COM SUCESSO
echo ===============================================================
echo.
echo Dashboard: http://localhost:8080/cockpit_dashboard_v3.html
echo Backend IA: http://localhost:5001
echo.
echo Para encerrar os servidores, feche as janelas de comando.
echo.

pause
