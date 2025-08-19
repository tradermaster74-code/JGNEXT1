#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Sistema de Gerenciamento de Integrações JGNEXT
Inclui Supabase, GitHub, Firebase, Google Drive, WeTransfer e outras integrações
"""

import os
import json
import requests
import base64
from datetime import datetime
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from flask import Flask, Blueprint, request, jsonify
from extensions import db


@dataclass
class Integration:
    name: str
    type: str
    status: str
    config: Dict[str, Any]
    last_sync: Optional[datetime] = None
    error_count: int = 0


class IntegrationsManager:
    """Gerenciador principal de integrações externas"""
    
    def __init__(self):
        self.integrations = {}
        self.webhooks = {}
        
    def register_integration(self, name: str, integration: Integration):
        """Registra uma nova integração"""
        self.integrations[name] = integration
        
    def get_integration(self, name: str) -> Optional[Integration]:
        """Obtém uma integração específica"""
        return self.integrations.get(name)
        
    def list_integrations(self) -> List[Integration]:
        """Lista todas as integrações"""
        return list(self.integrations.values())


class SupabaseIntegration:
    """Integração com Supabase"""
    
    def __init__(self, url: str, key: str):
        self.url = url
        self.key = key
        self.headers = {
            'apikey': key,
            'Authorization': f'Bearer {key}',
            'Content-Type': 'application/json'
        }
    
    def create_table(self, table_name: str, schema: Dict):
        """Cria uma tabela no Supabase"""
        endpoint = f"{self.url}/rest/v1/rpc/create_table"
        payload = {
            "table_name": table_name,
            "schema": schema
        }
        response = requests.post(endpoint, headers=self.headers, json=payload)
        return response.json()
    
    def insert_data(self, table: str, data: Dict):
        """Insere dados em uma tabela"""
        endpoint = f"{self.url}/rest/v1/{table}"
        response = requests.post(endpoint, headers=self.headers, json=data)
        return response.json()
    
    def query_data(self, table: str, filters: Dict = None):
        """Consulta dados de uma tabela"""
        endpoint = f"{self.url}/rest/v1/{table}"
        params = {}
        if filters:
            for key, value in filters.items():
                params[key] = f"eq.{value}"
        
        response = requests.get(endpoint, headers=self.headers, params=params)
        return response.json()
    
    def update_data(self, table: str, data: Dict, filters: Dict):
        """Atualiza dados em uma tabela"""
        endpoint = f"{self.url}/rest/v1/{table}"
        params = {}
        for key, value in filters.items():
            params[key] = f"eq.{value}"
        
        response = requests.patch(endpoint, headers=self.headers, json=data, params=params)
        return response.json()
    
    def authenticate_user(self, email: str, password: str):
        """Autentica um usuário"""
        endpoint = f"{self.url}/auth/v1/token?grant_type=password"
        payload = {
            "email": email,
            "password": password
        }
        response = requests.post(endpoint, headers=self.headers, json=payload)
        return response.json()


class GitHubIntegration:
    """Integração com GitHub"""
    
    def __init__(self, token: str):
        self.token = token
        self.headers = {
            'Authorization': f'token {token}',
            'Accept': 'application/vnd.github.v3+json'
        }
        self.base_url = 'https://api.github.com'
    
    def create_repository(self, name: str, description: str = "", private: bool = False):
        """Cria um novo repositório"""
        endpoint = f"{self.base_url}/user/repos"
        payload = {
            "name": name,
            "description": description,
            "private": private
        }
        response = requests.post(endpoint, headers=self.headers, json=payload)
        return response.json()
    
    def list_repositories(self):
        """Lista repositórios do usuário"""
        endpoint = f"{self.base_url}/user/repos"
        response = requests.get(endpoint, headers=self.headers)
        return response.json()
    
    def create_file(self, owner: str, repo: str, path: str, content: str, message: str):
        """Cria um arquivo no repositório"""
        endpoint = f"{self.base_url}/repos/{owner}/{repo}/contents/{path}"
        content_encoded = base64.b64encode(content.encode()).decode()
        payload = {
            "message": message,
            "content": content_encoded
        }
        response = requests.put(endpoint, headers=self.headers, json=payload)
        return response.json()
    
    def get_file(self, owner: str, repo: str, path: str):
        """Obtém um arquivo do repositório"""
        endpoint = f"{self.base_url}/repos/{owner}/{repo}/contents/{path}"
        response = requests.get(endpoint, headers=self.headers)
        data = response.json()
        if 'content' in data:
            content = base64.b64decode(data['content']).decode()
            data['decoded_content'] = content
        return data
    
    def create_webhook(self, owner: str, repo: str, url: str, events: List[str]):
        """Cria um webhook"""
        endpoint = f"{self.base_url}/repos/{owner}/{repo}/hooks"
        payload = {
            "name": "web",
            "active": True,
            "events": events,
            "config": {
                "url": url,
                "content_type": "json"
            }
        }
        response = requests.post(endpoint, headers=self.headers, json=payload)
        return response.json()
    
    def create_issue(self, owner: str, repo: str, title: str, body: str = ""):
        """Cria uma issue"""
        endpoint = f"{self.base_url}/repos/{owner}/{repo}/issues"
        payload = {
            "title": title,
            "body": body
        }
        response = requests.post(endpoint, headers=self.headers, json=payload)
        return response.json()


class FirebaseIntegration:
    """Integração com Firebase"""
    
    def __init__(self, project_id: str, api_key: str):
        self.project_id = project_id
        self.api_key = api_key
        self.base_url = f'https://{project_id}-default-rtdb.firebaseio.com'
        self.firestore_url = f'https://firestore.googleapis.com/v1/projects/{project_id}/databases/(default)/documents'
    
    def write_realtime_data(self, path: str, data: Dict):
        """Escreve dados no Realtime Database"""
        endpoint = f"{self.base_url}/{path}.json?auth={self.api_key}"
        response = requests.put(endpoint, json=data)
        return response.json()
    
    def read_realtime_data(self, path: str):
        """Lê dados do Realtime Database"""
        endpoint = f"{self.base_url}/{path}.json?auth={self.api_key}"
        response = requests.get(endpoint)
        return response.json()
    
    def add_firestore_document(self, collection: str, document_id: str, data: Dict):
        """Adiciona documento no Firestore"""
        endpoint = f"{self.firestore_url}/{collection}/{document_id}?key={self.api_key}"
        
        # Converte dados para formato Firestore
        firestore_data = {"fields": {}}
        for key, value in data.items():
            if isinstance(value, str):
                firestore_data["fields"][key] = {"stringValue": value}
            elif isinstance(value, int):
                firestore_data["fields"][key] = {"integerValue": str(value)}
            elif isinstance(value, bool):
                firestore_data["fields"][key] = {"booleanValue": value}
        
        response = requests.patch(endpoint, json=firestore_data)
        return response.json()
    
    def get_firestore_document(self, collection: str, document_id: str):
        """Obtém documento do Firestore"""
        endpoint = f"{self.firestore_url}/{collection}/{document_id}?key={self.api_key}"
        response = requests.get(endpoint)
        return response.json()
    
    def send_notification(self, token: str, title: str, body: str, data: Dict = None):
        """Envia notificação push via FCM"""
        endpoint = "https://fcm.googleapis.com/fcm/send"
        headers = {
            'Authorization': f'key={self.api_key}',
            'Content-Type': 'application/json'
        }
        
        payload = {
            "to": token,
            "notification": {
                "title": title,
                "body": body
            }
        }
        
        if data:
            payload["data"] = data
        
        response = requests.post(endpoint, headers=headers, json=payload)
        return response.json()


class GoogleDriveIntegration:
    """Integração com Google Drive"""
    
    def __init__(self, access_token: str):
        self.access_token = access_token
        self.headers = {
            'Authorization': f'Bearer {access_token}',
            'Content-Type': 'application/json'
        }
        self.base_url = 'https://www.googleapis.com/drive/v3'
        self.upload_url = 'https://www.googleapis.com/upload/drive/v3'
    
    def list_files(self, folder_id: str = None, mime_type: str = None):
        """Lista arquivos do Drive"""
        endpoint = f"{self.base_url}/files"
        params = {}
        
        query_parts = []
        if folder_id:
            query_parts.append(f"'{folder_id}' in parents")
        if mime_type:
            query_parts.append(f"mimeType='{mime_type}'")
        
        if query_parts:
            params['q'] = ' and '.join(query_parts)
        
        response = requests.get(endpoint, headers=self.headers, params=params)
        return response.json()
    
    def upload_file(self, file_name: str, file_content: bytes, parent_folder_id: str = None):
        """Faz upload de arquivo"""
        metadata = {
            'name': file_name
        }
        if parent_folder_id:
            metadata['parents'] = [parent_folder_id]
        
        # Upload em duas etapas para arquivos grandes
        endpoint = f"{self.upload_url}/files?uploadType=resumable"
        headers = {
            'Authorization': f'Bearer {self.access_token}',
            'Content-Type': 'application/json'
        }
        
        response = requests.post(endpoint, headers=headers, json=metadata)
        
        if response.status_code == 200:
            upload_url = response.headers.get('Location')
            upload_headers = {
                'Content-Type': 'application/octet-stream'
            }
            upload_response = requests.put(upload_url, headers=upload_headers, data=file_content)
            return upload_response.json()
        
        return response.json()
    
    def create_folder(self, folder_name: str, parent_folder_id: str = None):
        """Cria pasta no Drive"""
        endpoint = f"{self.base_url}/files"
        metadata = {
            'name': folder_name,
            'mimeType': 'application/vnd.google-apps.folder'
        }
        if parent_folder_id:
            metadata['parents'] = [parent_folder_id]
        
        response = requests.post(endpoint, headers=self.headers, json=metadata)
        return response.json()
    
    def share_file(self, file_id: str, email: str, role: str = 'reader'):
        """Compartilha arquivo"""
        endpoint = f"{self.base_url}/files/{file_id}/permissions"
        payload = {
            'role': role,
            'type': 'user',
            'emailAddress': email
        }
        response = requests.post(endpoint, headers=self.headers, json=payload)
        return response.json()
    
    def download_file(self, file_id: str):
        """Baixa arquivo"""
        endpoint = f"{self.base_url}/files/{file_id}?alt=media"
        response = requests.get(endpoint, headers=self.headers)
        return response.content


class WeTransferIntegration:
    """Integração com WeTransfer"""
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.headers = {
            'X-API-Key': api_key,
            'Content-Type': 'application/json'
        }
        self.base_url = 'https://dev.wetransfer.com/v2'
    
    def create_transfer(self, message: str, files: List[Dict]):
        """Cria um novo transfer"""
        endpoint = f"{self.base_url}/transfers"
        payload = {
            'message': message,
            'files': files
        }
        response = requests.post(endpoint, headers=self.headers, json=payload)
        return response.json()
    
    def upload_file(self, transfer_id: str, file_id: str, file_content: bytes):
        """Faz upload de arquivo para transfer"""
        # Primeiro, obter URL de upload
        endpoint = f"{self.base_url}/transfers/{transfer_id}/files/{file_id}/upload-url"
        response = requests.get(endpoint, headers=self.headers)
        
        if response.status_code == 200:
            upload_data = response.json()
            upload_url = upload_data.get('upload_url')
            
            # Upload do arquivo
            upload_response = requests.put(upload_url, data=file_content)
            return upload_response.status_code == 200
        
        return False
    
    def finalize_transfer(self, transfer_id: str):
        """Finaliza o transfer"""
        endpoint = f"{self.base_url}/transfers/{transfer_id}/finalize"
        response = requests.put(endpoint, headers=self.headers)
        return response.json()
    
    def get_transfer_info(self, transfer_id: str):
        """Obtém informações do transfer"""
        endpoint = f"{self.base_url}/transfers/{transfer_id}"
        response = requests.get(endpoint, headers=self.headers)
        return response.json()


class ZapierIntegration:
    """Integração com Zapier Webhooks"""
    
    def __init__(self):
        self.webhooks = {}
    
    def register_webhook(self, name: str, url: str):
        """Registra um webhook do Zapier"""
        self.webhooks[name] = url
    
    def trigger_webhook(self, name: str, data: Dict):
        """Dispara um webhook"""
        if name in self.webhooks:
            url = self.webhooks[name]
            response = requests.post(url, json=data)
            return response.status_code == 200
        return False


class IntegrationsAPIManager:
    """Gerenciador de APIs de integração"""
    
    def __init__(self):
        self.manager = IntegrationsManager()
        self.supabase = None
        self.github = None
        self.firebase = None
        self.google_drive = None
        self.wetransfer = None
        self.zapier = ZapierIntegration()
        
    def configure_supabase(self, url: str, key: str):
        """Configura integração Supabase"""
        self.supabase = SupabaseIntegration(url, key)
        integration = Integration(
            name="Supabase",
            type="database",
            status="active",
            config={"url": url, "key": key[:10] + "..."}
        )
        self.manager.register_integration("supabase", integration)
    
    def configure_github(self, token: str):
        """Configura integração GitHub"""
        self.github = GitHubIntegration(token)
        integration = Integration(
            name="GitHub",
            type="version_control",
            status="active",
            config={"token": token[:10] + "..."}
        )
        self.manager.register_integration("github", integration)
    
    def configure_firebase(self, project_id: str, api_key: str):
        """Configura integração Firebase"""
        self.firebase = FirebaseIntegration(project_id, api_key)
        integration = Integration(
            name="Firebase",
            type="backend_service",
            status="active",
            config={"project_id": project_id, "api_key": api_key[:10] + "..."}
        )
        self.manager.register_integration("firebase", integration)
    
    def configure_google_drive(self, access_token: str):
        """Configura integração Google Drive"""
        self.google_drive = GoogleDriveIntegration(access_token)
        integration = Integration(
            name="Google Drive",
            type="file_storage",
            status="active",
            config={"token": access_token[:10] + "..."}
        )
        self.manager.register_integration("google_drive", integration)
    
    def configure_wetransfer(self, api_key: str):
        """Configura integração WeTransfer"""
        self.wetransfer = WeTransferIntegration(api_key)
        integration = Integration(
            name="WeTransfer",
            type="file_transfer",
            status="active",
            config={"api_key": api_key[:10] + "..."}
        )
        self.manager.register_integration("wetransfer", integration)
    
    def get_integration_status(self):
        """Retorna status de todas as integrações"""
        return {
            "total_integrations": len(self.manager.integrations),
            "active_integrations": len([i for i in self.manager.integrations.values() if i.status == "active"]),
            "integrations": [
                {
                    "name": i.name,
                    "type": i.type,
                    "status": i.status,
                    "last_sync": i.last_sync.isoformat() if i.last_sync else None
                }
                for i in self.manager.integrations.values()
            ]
        }


# Instância global do gerenciador
integrations_api = IntegrationsAPIManager()


def init_integrations():
    """Inicializa integrações com configurações padrão"""
    # Configurações exemplo - em produção, usar variáveis de ambiente
    
    # Supabase
    supabase_url = os.getenv('SUPABASE_URL', 'https://your-project.supabase.co')
    supabase_key = os.getenv('SUPABASE_ANON_KEY', 'your-anon-key')
    if supabase_url != 'https://your-project.supabase.co':
        integrations_api.configure_supabase(supabase_url, supabase_key)
    
    # GitHub
    github_token = os.getenv('GITHUB_TOKEN')
    if github_token:
        integrations_api.configure_github(github_token)
    
    # Firebase
    firebase_project = os.getenv('FIREBASE_PROJECT_ID')
    firebase_key = os.getenv('FIREBASE_API_KEY')
    if firebase_project and firebase_key:
        integrations_api.configure_firebase(firebase_project, firebase_key)
    
    # Google Drive
    drive_token = os.getenv('GOOGLE_DRIVE_TOKEN')
    if drive_token:
        integrations_api.configure_google_drive(drive_token)
    
    # WeTransfer
    wetransfer_key = os.getenv('WETRANSFER_API_KEY')
    if wetransfer_key:
        integrations_api.configure_wetransfer(wetransfer_key)
    
    # Zapier webhooks exemplo
    integrations_api.zapier.register_webhook(
        'new_user', 
        os.getenv('ZAPIER_NEW_USER_WEBHOOK', 'https://hooks.zapier.com/hooks/catch/your-webhook')
    )


if __name__ == "__main__":
    # Teste básico das integrações
    init_integrations()
    status = integrations_api.get_integration_status()
    print("Status das Integrações:")
    print(json.dumps(status, indent=2, ensure_ascii=False))
