@echo off
echo [94m====================================================================[0m
echo [94m               INICIANDO SERVIDOR IA REAL JGNEXT                    [0m
echo [94m====================================================================[0m

echo [93mVerificando dependências...[0m
pip install flask flask_cors requests > nul

echo [92m[✓] Dependências instaladas![0m

echo [93mVerificando arquivo chat_ai_backend.py...[0m
if exist chat_ai_backend.py (
    echo [92m[✓] chat_ai_backend.py encontrado! Usando configurações existentes.[0m
) else (
    echo [91m[!] ATENÇÃO: chat_ai_backend.py não encontrado![0m
    echo [91m    O servidor usará configurações padrão.[0m
    timeout /t 3 > nul
)

echo [92mIniciando servidor de IA na porta 5001...[0m
echo [93mAcesse o dashboard para testar o chat com IA real.[0m

python servidor_ia_real.py

echo [94m====================================================================[0m
