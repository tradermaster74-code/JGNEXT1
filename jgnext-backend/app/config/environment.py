"""
Environment configuration
"""
import os
from enum import Enum
from typing import Dict, Any

class Environment(str, Enum):
    DEVELOPMENT = "development"
    TESTING = "testing"
    STAGING = "staging"
    PRODUCTION = "production"

def get_environment() -> Environment:
    """Get current environment from JGNEXT_ENV variable"""
    env = os.getenv("JGNEXT_ENV", "development").lower()
    
    if env == "production":
        return Environment.PRODUCTION
    elif env == "staging":
        return Environment.STAGING
    elif env == "testing":
        return Environment.TESTING
    else:
        return Environment.DEVELOPMENT

def get_environment_settings() -> Dict[str, Any]:
    """Get environment-specific settings"""
    env = get_environment()
    
    common_settings = {
        "app_name": "JGNEXT Enterprise Backend",
        "version": "2.0.0",
    }
    
    if env == Environment.PRODUCTION:
        return {
            **common_settings,
            "debug": False,
            "reload": False,
            "log_level": "INFO",
            "workers": 4,
            "timeout": 60,
        }
    elif env == Environment.STAGING:
        return {
            **common_settings,
            "debug": False,
            "reload": False,
            "log_level": "INFO",
            "workers": 2,
            "timeout": 60,
        }
    elif env == Environment.TESTING:
        return {
            **common_settings,
            "debug": True,
            "reload": True,
            "log_level": "DEBUG",
            "workers": 1,
            "timeout": 60,
        }
    else:  # DEVELOPMENT
        return {
            **common_settings,
            "debug": True,
            "reload": True,
            "log_level": "DEBUG",
            "workers": 1,
            "timeout": 60,
        }
