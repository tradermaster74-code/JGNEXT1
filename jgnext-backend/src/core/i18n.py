"""Simple i18n helper.

- Supports en-US and pt-BR initially
- Language normalization (en, en_US -> en-US; pt, pt_BR -> pt-BR)
- translate(key, lang, **kwargs) with fallback to en-US and then key/default

Extendable: add more keys to TRANSLATIONS or load from files in the future.
"""
from __future__ import annotations

from typing import Dict, Optional


# Canonical language codes supported
SUPPORTED_LANGS = {"en-US", "pt-BR"}

# Common aliases mapped to canonical codes
LANG_ALIASES: Dict[str, str] = {
    "en": "en-US",
    "en_us": "en-US",
    "en-us": "en-US",
    "en-Us": "en-US",
    "en_US": "en-US",
    "pt": "pt-BR",
    "pt_br": "pt-BR",
    "pt-br": "pt-BR",
    "pt-Br": "pt-BR",
    "pt_BR": "pt-BR",
}


TRANSLATIONS: Dict[str, Dict[str, str]] = {
    "en-US": {
        "api.online": "API Online",
        "auth.invalid_credentials": "Invalid credentials",
        "auth.missing_token": "Missing or invalid token",
        "user.created": "User created successfully",
        "user.exists": "Email already registered",
        "user.not_found": "User not found",
    # users v1 endpoints
    "users.list.success": "Users listed successfully",
    "users.create.success": "User created successfully",
    "users.get.success": "User found",
    "users.update.success": "User updated",
    "users.delete.success": "User deleted",
    "users.not_found": "User not found",
    },
    "pt-BR": {
        "api.online": "API Online",
        "auth.invalid_credentials": "Credenciais inválidas",
        "auth.missing_token": "Token ausente ou inválido",
        "user.created": "Usuário criado com sucesso",
        "user.exists": "Email já cadastrado",
        "user.not_found": "Usuário não encontrado",
    # users v1 endpoints
    "users.list.success": "Usuários listados com sucesso",
    "users.create.success": "Usuário criado com sucesso",
    "users.get.success": "Usuário encontrado",
    "users.update.success": "Usuário atualizado",
    "users.delete.success": "Usuário removido",
    "users.not_found": "Usuário não encontrado",
    },
}


def normalize_lang(lang: Optional[str]) -> str:
    """Normalize incoming language to a canonical code, defaulting to en-US."""
    if not lang:
        return "en-US"
    key = lang.replace("-", "_").lower()
    return LANG_ALIASES.get(key, lang if lang in SUPPORTED_LANGS else "en-US")


def translate(key: str, lang: Optional[str] = None, default: Optional[str] = None, **kwargs) -> str:
    """Translate a message key to the requested language.

    Fallback order: requested -> en-US -> default -> key
    Keyword arguments are interpolated using str.format.
    """
    canonical = normalize_lang(lang)
    # Try requested language
    text = TRANSLATIONS.get(canonical, {}).get(key)
    if text is None:
        # Fallback to en-US
        text = TRANSLATIONS.get("en-US", {}).get(key)
    if text is None:
        # Fallback to provided default or the key itself
        text = default or key
    try:
        return text.format(**kwargs) if kwargs else text
    except Exception:
        # If interpolation fails, return raw text
        return text
