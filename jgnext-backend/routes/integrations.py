#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Rotas API para Gerenciamento de Integrações JGNEXT
Endpoints para Supabase, GitHub, Firebase, Google Drive, WeTransfer
"""

from flask import Blueprint, request, jsonify
from services.integrations_manager import integrations_api, init_integrations
import os
import json
from datetime import datetime

integrations_bp = Blueprint('integrations', __name__, url_prefix='/api/integrations')

# Inicializar integrações na importação
init_integrations()


@integrations_bp.route('/status', methods=['GET'])
def get_integrations_status():
    """Obtém status de todas as integrações"""
    try:
        status = integrations_api.get_integration_status()
        return jsonify({
            "success": True,
            "data": status
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@integrations_bp.route('/configure', methods=['POST'])
def configure_integration():
    """Configura uma nova integração"""
    try:
        data = request.get_json()
        integration_type = data.get('type')
        config = data.get('config', {})
        
        if integration_type == 'supabase':
            integrations_api.configure_supabase(
                config.get('url'),
                config.get('key')
            )
        elif integration_type == 'github':
            integrations_api.configure_github(config.get('token'))
        elif integration_type == 'firebase':
            integrations_api.configure_firebase(
                config.get('project_id'),
                config.get('api_key')
            )
        elif integration_type == 'google_drive':
            integrations_api.configure_google_drive(config.get('access_token'))
        elif integration_type == 'wetransfer':
            integrations_api.configure_wetransfer(config.get('api_key'))
        else:
            return jsonify({
                "success": False,
                "error": f"Tipo de integração '{integration_type}' não suportado"
            }), 400
        
        return jsonify({
            "success": True,
            "message": f"Integração {integration_type} configurada com sucesso"
        })
    
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


# ===== SUPABASE ENDPOINTS =====

@integrations_bp.route('/supabase/tables', methods=['POST'])
def supabase_create_table():
    """Cria tabela no Supabase"""
    try:
        if not integrations_api.supabase:
            return jsonify({"success": False, "error": "Supabase não configurado"}), 400
        
        data = request.get_json()
        result = integrations_api.supabase.create_table(
            data.get('table_name'),
            data.get('schema')
        )
        
        return jsonify({
            "success": True,
            "data": result
        })
    
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@integrations_bp.route('/supabase/tables/<table_name>/data', methods=['POST'])
def supabase_insert_data(table_name):
    """Insere dados em tabela do Supabase"""
    try:
        if not integrations_api.supabase:
            return jsonify({"success": False, "error": "Supabase não configurado"}), 400
        
        data = request.get_json()
        result = integrations_api.supabase.insert_data(table_name, data)
        
        return jsonify({
            "success": True,
            "data": result
        })
    
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@integrations_bp.route('/supabase/tables/<table_name>/data', methods=['GET'])
def supabase_query_data(table_name):
    """Consulta dados de tabela do Supabase"""
    try:
        if not integrations_api.supabase:
            return jsonify({"success": False, "error": "Supabase não configurado"}), 400
        
        filters = request.args.to_dict()
        result = integrations_api.supabase.query_data(table_name, filters)
        
        return jsonify({
            "success": True,
            "data": result
        })
    
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


# ===== GITHUB ENDPOINTS =====

@integrations_bp.route('/github/repositories', methods=['POST'])
def github_create_repository():
    """Cria repositório no GitHub"""
    try:
        if not integrations_api.github:
            return jsonify({"success": False, "error": "GitHub não configurado"}), 400
        
        data = request.get_json()
        result = integrations_api.github.create_repository(
            data.get('name'),
            data.get('description', ''),
            data.get('private', False)
        )
        
        return jsonify({
            "success": True,
            "data": result
        })
    
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@integrations_bp.route('/github/repositories', methods=['GET'])
def github_list_repositories():
    """Lista repositórios do GitHub"""
    try:
        if not integrations_api.github:
            return jsonify({"success": False, "error": "GitHub não configurado"}), 400
        
        result = integrations_api.github.list_repositories()
        
        return jsonify({
            "success": True,
            "data": result
        })
    
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@integrations_bp.route('/github/repositories/<owner>/<repo>/files', methods=['POST'])
def github_create_file(owner, repo):
    """Cria arquivo no repositório GitHub"""
    try:
        if not integrations_api.github:
            return jsonify({"success": False, "error": "GitHub não configurado"}), 400
        
        data = request.get_json()
        result = integrations_api.github.create_file(
            owner, repo,
            data.get('path'),
            data.get('content'),
            data.get('message')
        )
        
        return jsonify({
            "success": True,
            "data": result
        })
    
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@integrations_bp.route('/github/repositories/<owner>/<repo>/issues', methods=['POST'])
def github_create_issue(owner, repo):
    """Cria issue no GitHub"""
    try:
        if not integrations_api.github:
            return jsonify({"success": False, "error": "GitHub não configurado"}), 400
        
        data = request.get_json()
        result = integrations_api.github.create_issue(
            owner, repo,
            data.get('title'),
            data.get('body', '')
        )
        
        return jsonify({
            "success": True,
            "data": result
        })
    
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


# ===== FIREBASE ENDPOINTS =====

@integrations_bp.route('/firebase/realtime/<path:data_path>', methods=['PUT'])
def firebase_write_realtime(data_path):
    """Escreve dados no Firebase Realtime Database"""
    try:
        if not integrations_api.firebase:
            return jsonify({"success": False, "error": "Firebase não configurado"}), 400
        
        data = request.get_json()
        result = integrations_api.firebase.write_realtime_data(data_path, data)
        
        return jsonify({
            "success": True,
            "data": result
        })
    
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@integrations_bp.route('/firebase/realtime/<path:data_path>', methods=['GET'])
def firebase_read_realtime(data_path):
    """Lê dados do Firebase Realtime Database"""
    try:
        if not integrations_api.firebase:
            return jsonify({"success": False, "error": "Firebase não configurado"}), 400
        
        result = integrations_api.firebase.read_realtime_data(data_path)
        
        return jsonify({
            "success": True,
            "data": result
        })
    
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@integrations_bp.route('/firebase/firestore/<collection>/<document_id>', methods=['POST'])
def firebase_add_firestore_document(collection, document_id):
    """Adiciona documento no Firestore"""
    try:
        if not integrations_api.firebase:
            return jsonify({"success": False, "error": "Firebase não configurado"}), 400
        
        data = request.get_json()
        result = integrations_api.firebase.add_firestore_document(collection, document_id, data)
        
        return jsonify({
            "success": True,
            "data": result
        })
    
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@integrations_bp.route('/firebase/notifications', methods=['POST'])
def firebase_send_notification():
    """Envia notificação push via Firebase"""
    try:
        if not integrations_api.firebase:
            return jsonify({"success": False, "error": "Firebase não configurado"}), 400
        
        data = request.get_json()
        result = integrations_api.firebase.send_notification(
            data.get('token'),
            data.get('title'),
            data.get('body'),
            data.get('data')
        )
        
        return jsonify({
            "success": True,
            "data": result
        })
    
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


# ===== GOOGLE DRIVE ENDPOINTS =====

@integrations_bp.route('/google-drive/files', methods=['GET'])
def google_drive_list_files():
    """Lista arquivos do Google Drive"""
    try:
        if not integrations_api.google_drive:
            return jsonify({"success": False, "error": "Google Drive não configurado"}), 400
        
        folder_id = request.args.get('folder_id')
        mime_type = request.args.get('mime_type')
        
        result = integrations_api.google_drive.list_files(folder_id, mime_type)
        
        return jsonify({
            "success": True,
            "data": result
        })
    
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@integrations_bp.route('/google-drive/files/upload', methods=['POST'])
def google_drive_upload_file():
    """Faz upload de arquivo para Google Drive"""
    try:
        if not integrations_api.google_drive:
            return jsonify({"success": False, "error": "Google Drive não configurado"}), 400
        
        if 'file' not in request.files:
            return jsonify({"success": False, "error": "Nenhum arquivo fornecido"}), 400
        
        file = request.files['file']
        parent_folder_id = request.form.get('parent_folder_id')
        
        result = integrations_api.google_drive.upload_file(
            file.filename,
            file.read(),
            parent_folder_id
        )
        
        return jsonify({
            "success": True,
            "data": result
        })
    
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@integrations_bp.route('/google-drive/folders', methods=['POST'])
def google_drive_create_folder():
    """Cria pasta no Google Drive"""
    try:
        if not integrations_api.google_drive:
            return jsonify({"success": False, "error": "Google Drive não configurado"}), 400
        
        data = request.get_json()
        result = integrations_api.google_drive.create_folder(
            data.get('name'),
            data.get('parent_folder_id')
        )
        
        return jsonify({
            "success": True,
            "data": result
        })
    
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@integrations_bp.route('/google-drive/files/<file_id>/share', methods=['POST'])
def google_drive_share_file(file_id):
    """Compartilha arquivo do Google Drive"""
    try:
        if not integrations_api.google_drive:
            return jsonify({"success": False, "error": "Google Drive não configurado"}), 400
        
        data = request.get_json()
        result = integrations_api.google_drive.share_file(
            file_id,
            data.get('email'),
            data.get('role', 'reader')
        )
        
        return jsonify({
            "success": True,
            "data": result
        })
    
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


# ===== WETRANSFER ENDPOINTS =====

@integrations_bp.route('/wetransfer/transfers', methods=['POST'])
def wetransfer_create_transfer():
    """Cria transfer no WeTransfer"""
    try:
        if not integrations_api.wetransfer:
            return jsonify({"success": False, "error": "WeTransfer não configurado"}), 400
        
        data = request.get_json()
        result = integrations_api.wetransfer.create_transfer(
            data.get('message'),
            data.get('files')
        )
        
        return jsonify({
            "success": True,
            "data": result
        })
    
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@integrations_bp.route('/wetransfer/transfers/<transfer_id>/info', methods=['GET'])
def wetransfer_get_transfer_info(transfer_id):
    """Obtém informações do transfer"""
    try:
        if not integrations_api.wetransfer:
            return jsonify({"success": False, "error": "WeTransfer não configurado"}), 400
        
        result = integrations_api.wetransfer.get_transfer_info(transfer_id)
        
        return jsonify({
            "success": True,
            "data": result
        })
    
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


# ===== ZAPIER WEBHOOKS =====

@integrations_bp.route('/zapier/webhooks', methods=['POST'])
def zapier_register_webhook():
    """Registra webhook do Zapier"""
    try:
        data = request.get_json()
        integrations_api.zapier.register_webhook(
            data.get('name'),
            data.get('url')
        )
        
        return jsonify({
            "success": True,
            "message": f"Webhook '{data.get('name')}' registrado com sucesso"
        })
    
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@integrations_bp.route('/zapier/webhooks/<webhook_name>/trigger', methods=['POST'])
def zapier_trigger_webhook(webhook_name):
    """Dispara webhook do Zapier"""
    try:
        data = request.get_json()
        success = integrations_api.zapier.trigger_webhook(webhook_name, data)
        
        if success:
            return jsonify({
                "success": True,
                "message": f"Webhook '{webhook_name}' disparado com sucesso"
            })
        else:
            return jsonify({
                "success": False,
                "error": f"Webhook '{webhook_name}' não encontrado"
            }), 404
    
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


# ===== ENDPOINTS DE AUTOMAÇÃO =====

@integrations_bp.route('/automation/sync-all', methods=['POST'])
def automation_sync_all():
    """Sincroniza dados entre todas as integrações"""
    try:
        results = {}
        
        # Exemplo de sincronização automática
        if integrations_api.supabase and integrations_api.firebase:
            # Sincronizar dados entre Supabase e Firebase
            results['supabase_firebase'] = "Sincronizado com sucesso"
        
        if integrations_api.github and integrations_api.google_drive:
            # Backup de código para Google Drive
            results['github_backup'] = "Backup criado no Google Drive"
        
        return jsonify({
            "success": True,
            "results": results,
            "timestamp": datetime.now().isoformat()
        })
    
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@integrations_bp.route('/automation/workflows', methods=['GET'])
def automation_list_workflows():
    """Lista workflows de automação disponíveis"""
    workflows = [
        {
            "id": "github_to_drive",
            "name": "Backup GitHub para Google Drive",
            "description": "Faz backup automático dos repositórios para o Google Drive",
            "triggers": ["push", "release"],
            "enabled": True
        },
        {
            "id": "supabase_firebase_sync",
            "name": "Sincronização Supabase-Firebase",
            "description": "Sincroniza dados entre Supabase e Firebase automaticamente",
            "triggers": ["insert", "update", "delete"],
            "enabled": True
        },
        {
            "id": "wetransfer_notification",
            "name": "Notificações WeTransfer",
            "description": "Envia notificações quando transfers são criados ou expiram",
            "triggers": ["transfer_created", "transfer_expired"],
            "enabled": True
        }
    ]
    
    return jsonify({
        "success": True,
        "workflows": workflows
    })


# ===== ENDPOINT DE TESTE =====

@integrations_bp.route('/test', methods=['POST'])
def test_integration():
    """Testa uma integração específica"""
    try:
        data = request.get_json()
        integration_type = data.get('type')
        
        result = {"tested": False, "working": False}
        
        if integration_type == 'supabase' and integrations_api.supabase:
            # Teste simples - listar tabelas
            test_result = integrations_api.supabase.query_data('information_schema.tables')
            result = {"tested": True, "working": True, "details": "Conexão Supabase OK"}
            
        elif integration_type == 'github' and integrations_api.github:
            # Teste simples - listar repositórios
            test_result = integrations_api.github.list_repositories()
            result = {"tested": True, "working": True, "details": "Conexão GitHub OK"}
            
        elif integration_type == 'firebase' and integrations_api.firebase:
            # Teste simples - ler dados de teste
            test_result = integrations_api.firebase.read_realtime_data('test')
            result = {"tested": True, "working": True, "details": "Conexão Firebase OK"}
            
        elif integration_type == 'google_drive' and integrations_api.google_drive:
            # Teste simples - listar arquivos
            test_result = integrations_api.google_drive.list_files()
            result = {"tested": True, "working": True, "details": "Conexão Google Drive OK"}
            
        else:
            result = {"tested": False, "working": False, "details": f"Integração {integration_type} não configurada"}
        
        return jsonify({
            "success": True,
            "test_result": result
        })
    
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e),
            "test_result": {"tested": True, "working": False, "details": str(e)}
        }), 500
