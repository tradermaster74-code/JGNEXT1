# JGNEXT Backend API

Backend API para o sistema JGNEXT Enterprise com FastAPI.

## Estrutura do Projeto

```
jgnext-backend/
│
├── app/                          # Core da aplicação
│   ├── __init__.py
│   ├── main.py                   # Ponto de entrada principal
│   ├── dependencies.py           # Dependências compartilhadas
│   ├── exceptions.py             # Exceções customizadas
│   │
│   ├── config/                   # Configurações
│   │   ├── __init__.py
│   │   ├── settings.py           # Configurações principais
│   │   └── environment.py        # Configurações por ambiente
│   │
│   ├── models/                   # Modelos de dados (SQLAlchemy)
│   │   ├── __init__.py
│   │   ├── base.py
│   │   ├── agent.py
│   │   └── ...
│   │
│   ├── schemas/                  # Esquemas de validação Pydantic
│   │   ├── __init__.py
│   │   ├── agent.py
│   │   └── ...
│   │
│   ├── services/                 # Lógica de negócios
│   │   ├── __init__.py
│   │   ├── ai_chat/
│   │   ├── agent/
│   │   └── tools/
│   │
│   ├── routers/                  # Rotas API
│   │   ├── __init__.py
│   │   ├── agent.py
│   │   └── ...
│   │
│   ├── database/                 # Configuração de banco de dados
│   │   ├── __init__.py
│   │   └── session.py
│   │
│   ├── security/                 # Autenticação e autorização
│   │   ├── __init__.py
│   │   └── jwt.py
│   │
│   └── utils/                    # Utilitários gerais
│       ├── __init__.py
│       ├── logging.py
│       └── helpers.py
│
├── tests/                        # Testes
│   ├── __init__.py
│   ├── conftest.py
│   ├── test_api/
│   └── test_services/
│
├── static/                       # Arquivos estáticos
│
├── main.py                       # Script de entrada
├── requirements.txt              # Dependências do projeto
└── README.md                     # Este arquivo
```

## Tecnologias

- FastAPI: Framework web rápido
- SQLAlchemy: ORM para banco de dados
- Pydantic: Validação de dados
- JWT: Autenticação com tokens
- OpenAI & Anthropic: Integração com IA

## Instalação

1. Clone o repositório

```bash
git clone https://github.com/seu-usuario/jgnext-backend.git
cd jgnext-backend
```

2. Instale as dependências

```bash
pip install -r requirements.txt
```

# JGNEXT Backend (FastAPI)

API moderna construída com FastAPI, SQLAlchemy (async), JWT e Alembic, com documentação automática (Swagger/Redoc).

## Documentação automática
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`
- OpenAPI JSON: `http://localhost:8000/openapi.json`

> Observação: A aplicação principal está em `src/api/main.py`.

## Requisitos
- Python 3.11
- Poetry
- Docker (opcional, para execução com Compose)

## Setup do projeto (local)
1. Instale dependências (Poetry):
	```bash
	poetry install
	```
2. Variáveis de ambiente principais:
	- `DATABASE_URL` (ex.: `postgresql+asyncpg://user:pass@localhost:5432/jgnext`)
	- `JWT_SECRET_KEY` (ex.: valor longo e aleatório)
	- `API_ALLOWED_ORIGIN` (ex.: `https://seu-dominio.com`)
3. Executar migrações:
	```bash
	alembic upgrade head
	```
4. Rodar a API:
	```bash
	uvicorn src.api.main:app --host 0.0.0.0 --port 8000 --reload
	```

## Rodando com Docker
1. Subir serviços (app, db, pgadmin):
	```bash
	docker compose up --build
	```
2. Endpoints úteis:
	- API: `http://localhost:8000`
	- Swagger: `http://localhost:8000/docs`
	- ReDoc: `http://localhost:8000/redoc`
	- pgAdmin: `http://localhost:5050` (login definido no docker-compose)

## Rodando testes
- Com Poetry:
  ```bash
  poetry run pytest -q
  ```
- Com pip:
  ```bash
  pytest -q
  ```

## Estrutura de pastas
```
jgnext-backend/
├─ src/
│  ├─ api/
│  │  ├─ main.py            # App FastAPI (Swagger/Redoc habilitados)
│  │  ├─ __init__.py        # Router raiz e include de v1
│  │  └─ v1/
│  │     ├─ __init__.py     # Agrupa rotas /api/v1
│  │     ├─ routes_chat.py  # Rotas de chat (exemplo)
│  │     └─ ...
│  ├─ core/
│  │  ├─ database.py        # SQLAlchemy async + get_db()
│  │  ├─ auth.py            # JWT, hash, get_current_user
│  │  └─ settings.py        # Configurações do app
│  ├─ models/
│  │  ├─ db.py              # Base, engine (legacy sync para Alembic)
│  │  └─ user.py            # Modelo User
│  └─ services/
│     ├─ user_service.py    # Criar/autenticar/buscar usuário
│     └─ external_service.py# Consumo de API externa
├─ tests/
│  └─ test_user.py          # Testes de criação/login/rota protegida
├─ migrations/              # Alembic (env.py, versions/)
├─ Dockerfile               # Build do app com Poetry e Uvicorn
├─ docker-compose.yml       # Serviços app, db (Postgres), pgadmin
├─ pyproject.toml           # Dependências e config do Poetry
└─ README.md
```

## Notas
- O Alembic está configurado para ler `DATABASE_URL`; para URLs assíncronas, convertemos para o dialeto sync durante as migrações.
- Ajuste `API_ALLOWED_ORIGIN` para o seu domínio em produção. No dev, `http://localhost:3000` está como padrão.
- O app inclui rotas de usuários (`/api/v1/users`, `/api/v1/login`, `/api/v1/users/me`) e exemplo de chat em `/api/v1/chat`.
