import json
import redis
from typing import Any, Optional
from functools import wraps
from datetime import timedelta
import os

# Configuração do Redis
REDIS_HOST = os.getenv('REDIS_HOST', 'localhost')
REDIS_PORT = int(os.getenv('REDIS_PORT', 6379))
REDIS_PASSWORD = os.getenv('REDIS_PASSWORD', None)
REDIS_DB = int(os.getenv('REDIS_DB', 0))

# Cliente Redis
redis_client = redis.Redis(
    host=REDIS_HOST,
    port=REDIS_PORT,
    password=REDIS_PASSWORD,
    db=REDIS_DB,
    decode_responses=True
)

def set_cache(key: str, value: Any, ttl: Optional[int] = 3600) -> bool:
    """
    Armazena um valor no cache com TTL configurável
    
    Args:
        key: Chave para armazenar o valor
        value: Valor a ser armazenado (será serializado como JSON)
        ttl: Tempo de vida em segundos (default 1h)
        
    Returns:
        bool: True se sucesso, False se erro
    """
    try:
        serialized = json.dumps(value)
        return redis_client.setex(key, ttl, serialized)
    except Exception as e:
        print(f"Erro ao setar cache: {str(e)}")
        return False

def get_cache(key: str) -> Optional[Any]:
    """
    Recupera um valor do cache
    
    Args:
        key: Chave do valor armazenado
        
    Returns:
        Any: Valor deserializado ou None se não encontrado
    """
    try:
        data = redis_client.get(key)
        if data:
            return json.loads(data)
        return None
    except Exception as e:
        print(f"Erro ao ler cache: {str(e)}")
        return None

def cache_with_ttl(ttl: int = 3600):
    """
    Decorator para cachear resultados de funções
    
    Args:
        ttl: Tempo de vida em segundos (default 1h)
    """
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            # Gera chave única baseada na função e argumentos
            cache_key = f"{func.__name__}:{str(args)}:{str(kwargs)}"
            
            # Tenta pegar do cache
            cached_value = get_cache(cache_key)
            if cached_value is not None:
                return cached_value
            
            # Se não está em cache, executa função e armazena
            result = func(*args, **kwargs)
            set_cache(cache_key, result, ttl)
            return result
        return wrapper
    return decorator

# Exemplo de uso no endpoint /users/me
"""
from src.core.cache import cache_with_ttl

@app.route('/users/me')
@jwt_required
@cache_with_ttl(ttl=300)  # Cache por 5 minutos
def get_current_user():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    return jsonify(user.to_dict())
"""
