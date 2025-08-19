@echo off
echo.
echo ==========================================================
echo    INICIANDO SERVIDOR SUPER SIMPLES JGNEXT (GARANTIDO)
echo ==========================================================
echo.

echo [1/3] Encerrando processos anteriores nas portas 5001 e 8080...
FOR /F "tokens=5" %%T IN ('netstat -a -n -o ^| findstr :5001') DO (
  taskkill /F /PID %%T > nul 2>&1
)
FOR /F "tokens=5" %%T IN ('netstat -a -n -o ^| findstr :8080') DO (
  taskkill /F /PID %%T > nul 2>&1
)

echo [2/3] Iniciando servidor de API super simples na porta 5001...
start "API JGNEXT" cmd /k "cd /d C:\Projeto JGNEXT3\jgnext-backend && python super_simple_server.py"

echo [3/3] Iniciando servidor web na porta 8080...
start "WEB JGNEXT" cmd /k "cd /d C:\Projeto JGNEXT3\jgnext-backend && python -m http.server 8080"

timeout /t 3 > nul

echo.
echo ==========================================================
echo    ACESSE O COCKPIT JGNEXT NO NAVEGADOR:
echo    http://localhost:8080/cockpit_dashboard_v3.html
echo ==========================================================
echo.
echo.

start "" "http://localhost:8080/cockpit_dashboard_v3.html"

echo Pressione qualquer tecla para sair...
pause > nul
