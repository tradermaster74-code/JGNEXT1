@echo off
echo Iniciando o ambiente JGNEXT...

echo 1. Verificando Python...
python --version 2>nul
if %errorlevel% neq 0 (
    echo Python nao encontrado! Por favor, instale o Python 3.8 ou superior.
    exit /b 1
)

echo 2. Verificando dependencias...
pip install flask flask-cors 2>nul

echo 3. Iniciando servidor de API...
start /b cmd /c "python api_server.py"
echo API iniciada em http://localhost:5001

echo 4. Iniciando servidor HTTP para a interface...
start /b cmd /c "python -m http.server 8080"
echo Interface web iniciada em http://localhost:8080

echo.
echo Ambiente JGNEXT iniciado com sucesso!
echo.
echo Para acessar o dashboard, abra o navegador em:
echo http://localhost:8080/cockpit_dashboard_v3.html
echo.
echo Pressione qualquer tecla para encerrar todos os servidores.
pause >nul

echo Encerrando servidores...
taskkill /f /im python.exe

echo Ambiente encerrado.
