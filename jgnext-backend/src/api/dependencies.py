# Arquivo de dependências para FastAPI
# Adicione funções/factories conforme necessário para os testes
"""
Mocks para testes automatizados
"""
import asyncio

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

security = HTTPBearer()

def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
	# Aceita apenas o token 'test-token' durante testes automatizados
	if credentials and credentials.credentials == "test-token":
		return {"user_id": "test-user"}
	raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token inválido")
# Arquivo de dependências para FastAPI
# Adicione funções/factories conforme necessário para os testes
"""
Mocks para testes automatizados
"""
import asyncio

async def get_session():
	class DummySession:
		async def execute(self, *args, **kwargs):
			class DummyResult:
				def scalar_one_or_none(self):
					return 42
				@property
				def rowcount(self):
					return 5
			result = DummyResult()
			# Garante que fetchall é função normal, não coroutine
			setattr(result, "fetchall", lambda: [(1,), (2,), (3,)])
			return result
	yield DummySession()
