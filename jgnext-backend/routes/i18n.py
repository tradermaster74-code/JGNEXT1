#!/usr/bin/env python3
"""
🌍 JGNEXT - API de Internacionalização (I18N)
Fornece endpoints para suporte multilíngue completo
"""

import json
import os
from flask import Blueprint, jsonify, request, current_app
from datetime import datetime

# Blueprint para I18N
i18n_bp = Blueprint('i18n', __name__, url_prefix='/api/i18n')

def load_languages():
    """Carrega dados de idiomas dos arquivos JSON"""
    try:
        # Carregar idiomas suportados
        supported_path = os.path.join(current_app.root_path, 'i18n', 'supported_languages.json')
        with open(supported_path, 'r', encoding='utf-8') as f:
            supported_data = json.load(f)
        
        # Carregar traduções principais
        languages_path = os.path.join(current_app.root_path, 'i18n', 'languages.json')
        with open(languages_path, 'r', encoding='utf-8') as f:
            translations_data = json.load(f)
        
        return supported_data, translations_data
    except Exception as e:
        current_app.logger.error(f"Erro ao carregar idiomas: {e}")
        return None, None

@i18n_bp.route('/languages', methods=['GET'])
def get_languages():
    """
    📋 GET /api/i18n/languages
    Retorna lista de todos os idiomas suportados
    """
    try:
        supported_data, _ = load_languages()
        
        if not supported_data:
            return jsonify({
                'error': 'Erro ao carregar idiomas',
                'available_languages': [],
                'total_count': 0
            }), 500
        
        return jsonify({
            'status': 'success',
            'available_languages': supported_data['available_languages'],
            'default_language': supported_data['default_language'],
            'total_count': supported_data['total_count'],
            'last_updated': supported_data['last_updated'],
            'timestamp': datetime.utcnow().isoformat()
        })
        
    except Exception as e:
        current_app.logger.error(f"Erro no endpoint /languages: {e}")
        return jsonify({
            'error': 'Erro interno do servidor',
            'message': str(e)
        }), 500

@i18n_bp.route('/translations/<language_code>', methods=['GET'])
def get_translations(language_code):
    """
    🔤 GET /api/i18n/translations/<language_code>
    Retorna traduções para um idioma específico
    """
    try:
        _, translations_data = load_languages()
        
        if not translations_data:
            return jsonify({
                'error': 'Erro ao carregar traduções'
            }), 500
        
        if language_code not in translations_data:
            return jsonify({
                'error': f'Idioma {language_code} não suportado',
                'available_languages': list(translations_data.keys())
            }), 404
        
        language_info = translations_data[language_code]
        
        return jsonify({
            'status': 'success',
            'language': {
                'code': language_code,
                'name': language_info['name'],
                'flag': language_info['flag'],
                'translations': language_info['translations']
            },
            'timestamp': datetime.utcnow().isoformat()
        })
        
    except Exception as e:
        current_app.logger.error(f"Erro no endpoint /translations/{language_code}: {e}")
        return jsonify({
            'error': 'Erro interno do servidor',
            'message': str(e)
        }), 500

@i18n_bp.route('/set-language', methods=['POST'])
def set_language():
    """
    🔧 POST /api/i18n/set-language
    Define idioma preferido do usuário
    """
    try:
        data = request.get_json()
        
        if not data or 'language_code' not in data:
            return jsonify({
                'error': 'Código do idioma é obrigatório',
                'required_fields': ['language_code']
            }), 400
        
        language_code = data['language_code']
        
        # Verificar se o idioma é suportado
        supported_data, _ = load_languages()
        
        if not supported_data:
            return jsonify({
                'error': 'Erro ao verificar idiomas suportados'
            }), 500
        
        supported_codes = [lang['code'] for lang in supported_data['available_languages']]
        
        if language_code not in supported_codes:
            return jsonify({
                'error': f'Idioma {language_code} não suportado',
                'supported_languages': supported_codes
            }), 400
        
        # Aqui você pode salvar a preferência do usuário no banco
        # Por enquanto, apenas confirmamos que foi aceito
        
        return jsonify({
            'status': 'success',
            'message': f'Idioma definido para {language_code}',
            'language_code': language_code,
            'timestamp': datetime.utcnow().isoformat()
        })
        
    except Exception as e:
        current_app.logger.error(f"Erro no endpoint /set-language: {e}")
        return jsonify({
            'error': 'Erro interno do servidor',
            'message': str(e)
        }), 500

@i18n_bp.route('/detect', methods=['GET'])
def detect_language():
    """
    🔍 GET /api/i18n/detect
    Detecta idioma preferido do navegador
    """
    try:
        # Obter idiomas aceitos pelo navegador
        accept_languages = request.headers.get('Accept-Language', '')
        
        # Parse dos idiomas aceitos
        browser_languages = []
        if accept_languages:
            for lang in accept_languages.split(','):
                lang_code = lang.split(';')[0].strip()
                browser_languages.append(lang_code)
        
        # Carregar idiomas suportados
        supported_data, _ = load_languages()
        
        if not supported_data:
            return jsonify({
                'error': 'Erro ao carregar idiomas suportados',
                'detected_language': 'pt-BR'
            }), 500
        
        supported_codes = [lang['code'] for lang in supported_data['available_languages']]
        
        # Encontrar correspondência
        detected_language = supported_data['default_language']
        
        for browser_lang in browser_languages:
            if browser_lang in supported_codes:
                detected_language = browser_lang
                break
            
            # Verificar correspondência parcial (ex: 'pt' -> 'pt-BR')
            for supported_code in supported_codes:
                if browser_lang.split('-')[0] == supported_code.split('-')[0]:
                    detected_language = supported_code
                    break
        
        return jsonify({
            'status': 'success',
            'detected_language': detected_language,
            'browser_languages': browser_languages,
            'timestamp': datetime.utcnow().isoformat()
        })
        
    except Exception as e:
        current_app.logger.error(f"Erro no endpoint /detect: {e}")
        return jsonify({
            'error': 'Erro interno do servidor',
            'message': str(e)
        }), 500

@i18n_bp.route('/status', methods=['GET'])
def get_i18n_status():
    """
    📊 GET /api/i18n/status
    Retorna status do sistema de internacionalização
    """
    try:
        supported_data, translations_data = load_languages()
        
        if not supported_data or not translations_data:
            return jsonify({
                'status': 'error',
                'message': 'Erro ao carregar dados de idiomas'
            }), 500
        
        # Estatísticas
        total_languages = len(supported_data['available_languages'])
        languages_with_translations = len(translations_data)
        
        coverage_percentage = (languages_with_translations / total_languages) * 100
        
        return jsonify({
            'status': 'success',
            'i18n_system': {
                'active': True,
                'total_supported_languages': total_languages,
                'languages_with_translations': languages_with_translations,
                'coverage_percentage': round(coverage_percentage, 2),
                'default_language': supported_data['default_language'],
                'last_updated': supported_data['last_updated']
            },
            'endpoints': [
                '/api/i18n/languages',
                '/api/i18n/translations/<language_code>',
                '/api/i18n/set-language',
                '/api/i18n/detect',
                '/api/i18n/status'
            ],
            'timestamp': datetime.utcnow().isoformat()
        })
        
    except Exception as e:
        current_app.logger.error(f"Erro no endpoint /status: {e}")
        return jsonify({
            'error': 'Erro interno do servidor',
            'message': str(e)
        }), 500

# Função para registrar o blueprint
def register_i18n_routes(app):
    """Registra rotas de I18N na aplicação Flask"""
    app.register_blueprint(i18n_bp)
    app.logger.info("🌍 Rotas de I18N registradas com sucesso")
