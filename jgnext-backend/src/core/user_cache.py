from functools import wraps
from flask import jsonify
from src.core.cache import get_cache, set_cache
import hashlib

def cache_user_response(ttl: int = 300):
    """
    Decorator específico para cachear respostas de usuários
    com suporte a invalidação seletiva
    """
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            # Pega o user_id do token JWT
            from flask_jwt_extended import get_jwt_identity
            user_id = get_jwt_identity()
            
            # Cria uma chave única para o cache do usuário
            cache_key = f"user:{user_id}:profile"
            
            # Tenta pegar do cache
            cached_data = get_cache(cache_key)
            if cached_data is not None:
                return jsonify(cached_data)
            
            # Se não está em cache, executa a função original
            response = f(*args, **kwargs)
            data = response.get_json()
            
            # Armazena no cache
            set_cache(cache_key, data, ttl)
            
            return response
        return decorated_function
    return decorator

def invalidate_user_cache(user_id: str):
    """
    Invalida o cache de um usuário específico
    """
    cache_key = f"user:{user_id}:profile"
    redis_client.delete(cache_key)
