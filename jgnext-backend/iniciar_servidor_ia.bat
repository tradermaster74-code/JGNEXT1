@echo off
echo [94m====================================================================[0m
echo [94m               INICIANDO SERVIDOR IA JGNEXT                         [0m
echo [94m====================================================================[0m

echo [92mIniciando servidor de IA na porta 5001...[0m
start "Servidor IA" /min cmd /c "python servidor_ia.py"
timeout /t 2 > nul

echo [92m[✓] Servidor de IA iniciado![0m
echo [93mNavegue para http://localhost:5001 para verificar o status[0m

echo [94m====================================================================[0m
echo [93mPressione qualquer tecla para encerrar os servidores...[0m
pause > nul

taskkill /f /im python.exe /fi "WINDOWTITLE eq Servidor IA*"
echo [92mServidores encerrados![0m
timeout /t 2 > nul
