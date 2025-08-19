import requests

# 1. Login
login = requests.post(
    "http://127.0.0.1:5000/api/login",
    json={"email": "luna.salles@jgnext.com", "password": "Luna2025*"}
)
print("Login:", login.json())
token = login.json().get("access_token")
if not token:
    print("Não foi possível obter o token JWT.")
    exit()

headers = {"Authorization": f"Bearer {token}"}

# 2. Listar agentes
agents = requests.get("http://127.0.0.1:5000/api/agents", headers=headers)
print("Agentes:", agents.json())
if not agents.json():
    print("Nenhum agente encontrado.")
    exit()
agent_id = agents.json()[0]["id"]

# 3. Perguntar ao agente
pergunta = requests.post(
    f"http://127.0.0.1:5000/api/agent/{agent_id}/ask",
    headers=headers,
    json={"question": "Qual sua função?", "ia_type": "claude"}
)
print("Resposta do agente:", pergunta.json())