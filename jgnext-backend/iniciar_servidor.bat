@echo off
echo.
echo ============================================================
echo        INICIANDO SERVIDOR JGNEXT (MODO SIMPLICADO)
echo ============================================================
echo.

REM Encerrar qualquer processo Python anterior nas portas 5001 e 8080
echo [1/4] Verificando e liberando portas...
FOR /F "tokens=5" %%T IN ('netstat -a -n -o ^| findstr :5001') DO (
  taskkill /F /PID %%T > nul 2>&1
)
FOR /F "tokens=5" %%T IN ('netstat -a -n -o ^| findstr :8080') DO (
  taskkill /F /PID %%T > nul 2>&1
)

REM Instalar dependências
echo [2/4] Verificando dependências...
pip install flask flask-cors > nul 2>&1

REM Iniciar servidor simples
echo [3/4] Iniciando servidor...
start cmd /k "cd /d C:\Projeto JGNEXT3\jgnext-backend && python chat_simple_server.py"

REM Aguardar 2 segundos para o servidor iniciar
timeout /t 2 > nul

REM Iniciar servidor HTTP para servir os arquivos
echo [4/4] Iniciando servidor web...
start cmd /k "cd /d C:\Projeto JGNEXT3\jgnext-backend && python -m http.server 8080"

REM Aguardar 2 segundos para o segundo servidor iniciar
timeout /t 2 > nul

echo.
echo ============================================================
echo        SERVIDOR INICIADO COM SUCESSO!
echo ============================================================
echo.
echo Para acessar o cockpit, abra o navegador em:
echo.
echo    http://localhost:8080/cockpit_dashboard_v3.html
echo.
echo (Os servidores estão rodando em janelas de comando separadas)
echo.
pause
