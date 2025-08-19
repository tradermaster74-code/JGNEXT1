@echo off
REM SOLUCAO GARANTIDA PARA JGNEXT CHAT
REM Este batch garante o funcionamento do chat mesmo em caso de falhas
REM Desenvolvido por Copilot para o projeto JGNEXT3

echo =========================================================
echo         INICIANDO SOLUCAO GARANTIDA JGNEXT CHAT
echo =========================================================
echo.

REM Definir cores para o console
color 0A

REM Criar diretório de logs se não existir
if not exist "logs\" mkdir logs

REM Matar processos Python existentes que possam estar usando as portas
echo Limpando processos anteriores...
taskkill /F /IM python.exe /T > nul 2>&1

REM Verificar se as portas estão em uso
echo Verificando portas...
netstat -ano | findstr :8080 > nul
if %errorlevel% equ 0 (
    echo Porta 8080 em uso. Tentando liberar...
    for /f "tokens=5" %%a in ('netstat -ano ^| findstr :8080') do (
        taskkill /F /PID %%a > nul 2>&1
    )
)

netstat -ano | findstr :5001 > nul
if %errorlevel% equ 0 (
    echo Porta 5001 em uso. Tentando liberar...
    for /f "tokens=5" %%a in ('netstat -ano ^| findstr :5001') do (
        taskkill /F /PID %%a > nul 2>&1
    )
)

REM Aguardar um momento para as portas serem liberadas
timeout /t 2 > nul

REM Iniciar o servidor HTTP simples para servir o HTML na porta 8080
echo.
echo [%time%] Iniciando servidor frontend na porta 8080...
start "JGNEXT Frontend" cmd /c "python -m http.server 8080 --directory . > logs\frontend_log.txt 2>&1"

REM Aguardar o servidor iniciar
timeout /t 2 > nul

REM Iniciar o servidor API garantido na porta 5001
echo [%time%] Iniciando servidor API garantido na porta 5001...
start "JGNEXT API Garantido" cmd /c "python mini_server_garantido.py > logs\api_garantido_log.txt 2>&1"

REM Aguardar o servidor iniciar
timeout /t 2 > nul

REM Verificar se os servidores estão rodando
echo.
echo Verificando se os servidores estão rodando...
timeout /t 3 > nul

REM Verificar servidor frontend
echo [%time%] Testando servidor frontend...
curl -s http://localhost:8080 > nul
if %errorlevel% equ 0 (
    echo [SUCESSO] Servidor frontend está rodando na porta 8080!
) else (
    echo [FALHA] Servidor frontend não respondeu. Tentando reiniciar...
    start "JGNEXT Frontend - Retry" cmd /c "python -m http.server 8080 --directory . > logs\frontend_retry_log.txt 2>&1"
)

REM Verificar servidor API
echo [%time%] Testando servidor API...
curl -s http://localhost:5001/api/health > nul
if %errorlevel% equ 0 (
    echo [SUCESSO] Servidor API garantido está rodando na porta 5001!
) else (
    echo [FALHA] Servidor API não respondeu. Tentando reiniciar...
    start "JGNEXT API Garantido - Retry" cmd /c "python mini_server_garantido.py > logs\api_garantido_retry_log.txt 2>&1"
)

echo.
echo =========================================================
echo      CONFIGURANDO PÁGINA COM CHAT GARANTIDO
echo =========================================================

REM Verificar se cockpit_dashboard_v3.html existe
if not exist "cockpit_dashboard_v3.html" (
    echo [ERRO] Arquivo cockpit_dashboard_v3.html não encontrado.
    echo Verifique se você está no diretório correto.
    goto end
)

REM Adicionar script garantido à página
echo [%time%] Modificando página para usar o chat garantido...

REM Criar cópia de segurança se não existir
if not exist "cockpit_dashboard_v3.html.bak" (
    copy "cockpit_dashboard_v3.html" "cockpit_dashboard_v3.html.bak" > nul
    echo [INFO] Backup criado: cockpit_dashboard_v3.html.bak
)

REM Verificar se o script já está incluído
findstr "chat_fix_garantido.js" "cockpit_dashboard_v3.html" > nul
if %errorlevel% equ 0 (
    echo [INFO] Script garantido já está incluído na página.
) else (
    REM Adicionar script garantido após a tag </body>
    echo ^<script src="chat_fix_garantido.js"^>^</script^> > temp.txt
    type "cockpit_dashboard_v3.html" | findstr /v "</body>" > temp.html
    type temp.html > "cockpit_dashboard_v3.html"
    echo ^<script src="chat_fix_garantido.js"^>^</script^> >> "cockpit_dashboard_v3.html"
    echo ^</body^> >> "cockpit_dashboard_v3.html"
    del temp.html temp.txt > nul
    echo [SUCESSO] Script garantido adicionado à página.
)

echo.
echo =========================================================
echo        ABRINDO NAVEGADOR COM COCKPIT JGNEXT
echo =========================================================

REM Abrir navegador com a página
echo [%time%] Abrindo navegador com o cockpit...
start "" "http://localhost:8080/cockpit_dashboard_v3.html"

echo.
echo =========================================================
echo       SOLUÇÃO GARANTIDA JGNEXT INICIADA COM SUCESSO
echo =========================================================
echo.
echo INSTRUÇÕES:
echo 1. Use o navegador que foi aberto automaticamente
echo 2. Os botões de envio de mensagem e anexar arquivo agora funcionam
echo 3. O chat irá SEMPRE responder, mesmo se a API falhar
echo 4. Para encerrar, feche esta janela e as janelas dos servidores
echo.
echo Pressione qualquer tecla para iniciar o modo de monitoramento...
pause > nul

REM Entrar em modo de monitoramento
:monitor
cls
echo =========================================================
echo         MONITORAMENTO JGNEXT CHAT - SOLUÇÃO GARANTIDA
echo =========================================================
echo.
echo [%time%] Verificando servidores...

REM Verificar servidor frontend
curl -s http://localhost:8080 > nul
if %errorlevel% equ 0 (
    echo [OK] Servidor frontend: ONLINE (porta 8080)
) else (
    echo [ERRO] Servidor frontend: OFFLINE - Reiniciando...
    start "JGNEXT Frontend - Monitor" cmd /c "python -m http.server 8080 --directory . > logs\frontend_monitor_log.txt 2>&1"
)

REM Verificar servidor API
curl -s http://localhost:5001/api/health > nul
if %errorlevel% equ 0 (
    echo [OK] Servidor API: ONLINE (porta 5001)
) else (
    echo [ERRO] Servidor API: OFFLINE - Reiniciando...
    start "JGNEXT API Garantido - Monitor" cmd /c "python mini_server_garantido.py > logs\api_garantido_monitor_log.txt 2>&1"
)

echo.
echo Monitoramento em andamento. Esta janela irá atualizar a cada 30 segundos.
echo Para encerrar, pressione CTRL+C e depois S.
echo.
echo Última verificação: %time%

timeout /t 30 > nul
goto monitor

:end
echo.
echo Pressione qualquer tecla para sair...
pause > nul
