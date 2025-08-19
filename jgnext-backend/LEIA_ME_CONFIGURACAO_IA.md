# JGNEXT Backend - Configuração da API 

Este arquivo contém instruções para configurar o backend de IA do sistema JGNEXT.

## Requisitos

- Python 3.6 ou superior
- Dependências: `flask`, `flask-cors`, `requests`

## Configuração da API

Para utilizar o sistema com IA real (não simulada), você precisa editar o arquivo `chat_ai_backend.py` e adicionar sua chave da API OpenAI:

1. Abra o arquivo `chat_ai_backend.py`
2. Localize a seção de chaves API (aproximadamente linha 20):

```python
API_KEYS = {
    "openai": "sk-",  # Substitua com sua chave real da OpenAI
    "groq": "",       # Substitua com sua chave Groq se tiver
    "anthropic": "",  # Substitua com sua chave Anthropic se tiver
}
```

3. Substitua `"sk-"` pela sua chave da API OpenAI
4. Salve o arquivo

## Inicialização do Sistema

Existem dois modos de iniciar o sistema:

### Modo Real (com IA completa)

Execute o arquivo `iniciar_jgnext_real.bat` para iniciar:
- Backend de IA na porta 5001
- Servidor HTTP na porta 8080
- Abre automaticamente o dashboard no navegador

### Modo de Desenvolvimento

Se preferir iniciar manualmente, você pode:

1. Iniciar o backend de IA:
```
python chat_ai_backend.py
```

2. Iniciar o servidor HTTP (em outro terminal):
```
python -m http.server 8080
```

3. Acessar o dashboard em:
```
http://localhost:8080/cockpit_dashboard_v3.html
```

## Resolução de Problemas

Se encontrar problemas de conexão, verifique:

1. Os servidores estão rodando nas portas corretas
2. Não há firewalls bloqueando as conexões
3. Os logs nos terminais para mensagens de erro
4. Use a página `verificar_conexao.html` para diagnósticos

## Personalização

Para personalizar os agentes, edite o dicionário `AGENTS` no arquivo `chat_ai_backend.py`:

- Modifique os prompts de sistema para alterar a personalidade
- Altere o modelo usado ("gpt-3.5-turbo", "gpt-4", etc.)
- Adicione novos agentes seguindo o mesmo formato
