@echo off
echo [94m====================================================================[0m
echo [94m          SOLUCAO JGNEXT - CHAT IA PROFISSIONAL                     [0m
echo [94m====================================================================[0m

echo [92mIniciando servidor de IA na porta 5001...[0m
start "Servidor IA" cmd /c "python servidor_ia_simples.py"

timeout /t 3 > nul

echo [92mIniciando servidor HTTP para frontend...[0m
start "Servidor HTTP" cmd /c "python -m http.server 8080"

echo [92m[✓] Servidores iniciados! Acessando dashboard...[0m
timeout /t 2 > nul

start http://localhost:8080/cockpit_dashboard_v3.html

echo [94m====================================================================[0m
echo [93mPressione qualquer tecla para encerrar todos os servidores...[0m
pause > nul

taskkill /f /im python.exe
echo [92mServidores encerrados![0m
timeout /t 2 > nul
