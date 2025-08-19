#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para criar templates de integrações padrão
Inclui Supabase, GitHub, Firebase, Google Drive, WeTransfer
"""

import sqlite3
import json
from datetime import datetime

def create_integration_templates():
    """Cria templates padrão de integrações"""
    
    conn = sqlite3.connect('instance/jgnext.db')
    cursor = conn.cursor()
    
    # Criar tabela se não existir
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS integration_templates (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name VARCHAR(100) NOT NULL,
            category VARCHAR(50) NOT NULL,
            integration_type VARCHAR(50) NOT NULL,
            description TEXT,
            config_template TEXT,
            required_fields TEXT,
            optional_fields TEXT,
            example_config TEXT,
            documentation_url VARCHAR(500),
            is_public BOOLEAN DEFAULT 1,
            usage_count INTEGER DEFAULT 0,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    templates = [
        {
            'name': 'Supabase Database',
            'category': 'database',
            'integration_type': 'supabase',
            'description': 'Integração com banco de dados Supabase para operações CRUD e autenticação',
            'config_template': {
                'url': 'https://your-project.supabase.co',
                'anon_key': 'your-anon-key',
                'service_role_key': 'your-service-role-key',
                'auth_enabled': True,
                'realtime_enabled': False
            },
            'required_fields': ['url', 'anon_key'],
            'optional_fields': ['service_role_key', 'auth_enabled', 'realtime_enabled'],
            'example_config': {
                'url': 'https://abc123.supabase.co',
                'anon_key': 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...',
                'auth_enabled': True
            },
            'documentation_url': 'https://supabase.com/docs'
        },
        {
            'name': 'GitHub Repository',
            'category': 'version_control',
            'integration_type': 'github',
            'description': 'Integração com GitHub para gerenciamento de repositórios, issues e pull requests',
            'config_template': {
                'token': 'your-github-token',
                'username': 'your-username',
                'organization': 'your-org',
                'webhook_url': 'https://your-app.com/webhooks/github',
                'events': ['push', 'pull_request', 'issues']
            },
            'required_fields': ['token'],
            'optional_fields': ['username', 'organization', 'webhook_url', 'events'],
            'example_config': {
                'token': 'ghp_abc123...',
                'username': 'myuser',
                'events': ['push', 'issues']
            },
            'documentation_url': 'https://docs.github.com/en/rest'
        },
        {
            'name': 'Firebase Backend',
            'category': 'backend_service',
            'integration_type': 'firebase',
            'description': 'Integração com Firebase para Realtime Database, Firestore e FCM',
            'config_template': {
                'project_id': 'your-project-id',
                'api_key': 'your-api-key',
                'auth_domain': 'your-project.firebaseapp.com',
                'database_url': 'https://your-project-default-rtdb.firebaseio.com',
                'messaging_sender_id': 'your-sender-id',
                'fcm_enabled': True
            },
            'required_fields': ['project_id', 'api_key'],
            'optional_fields': ['auth_domain', 'database_url', 'messaging_sender_id', 'fcm_enabled'],
            'example_config': {
                'project_id': 'my-project-123',
                'api_key': 'AIzaSyAbc123...',
                'fcm_enabled': True
            },
            'documentation_url': 'https://firebase.google.com/docs'
        },
        {
            'name': 'Google Drive Storage',
            'category': 'file_storage',
            'integration_type': 'google_drive',
            'description': 'Integração com Google Drive para armazenamento e compartilhamento de arquivos',
            'config_template': {
                'access_token': 'your-access-token',
                'refresh_token': 'your-refresh-token',
                'client_id': 'your-client-id',
                'client_secret': 'your-client-secret',
                'default_folder_id': 'folder-id',
                'auto_share': False
            },
            'required_fields': ['access_token'],
            'optional_fields': ['refresh_token', 'client_id', 'client_secret', 'default_folder_id', 'auto_share'],
            'example_config': {
                'access_token': 'ya29.abc123...',
                'default_folder_id': '1ABc2DEf3GHi4JKl5MNp6QRs7TUv8WXy9Z',
                'auto_share': False
            },
            'documentation_url': 'https://developers.google.com/drive/api/v3/about-sdk'
        },
        {
            'name': 'WeTransfer File Transfer',
            'category': 'file_transfer',
            'integration_type': 'wetransfer',
            'description': 'Integração com WeTransfer para envio de arquivos grandes',
            'config_template': {
                'api_key': 'your-api-key',
                'default_message': 'Arquivos enviados via JGNEXT',
                'expiry_days': 7,
                'password_protected': False,
                'download_notifications': True
            },
            'required_fields': ['api_key'],
            'optional_fields': ['default_message', 'expiry_days', 'password_protected', 'download_notifications'],
            'example_config': {
                'api_key': 'wt_abc123...',
                'default_message': 'Arquivos do projeto',
                'expiry_days': 7
            },
            'documentation_url': 'https://developers.wetransfer.com/'
        },
        {
            'name': 'Slack Messaging',
            'category': 'communication',
            'integration_type': 'slack',
            'description': 'Integração com Slack para envio de mensagens e notificações',
            'config_template': {
                'bot_token': 'xoxb-your-bot-token',
                'webhook_url': 'https://hooks.slack.com/services/...',
                'default_channel': '#general',
                'username': 'JGNEXT Bot',
                'icon_emoji': ':robot_face:'
            },
            'required_fields': ['bot_token'],
            'optional_fields': ['webhook_url', 'default_channel', 'username', 'icon_emoji'],
            'example_config': {
                'bot_token': 'xoxb-123456789...',
                'default_channel': '#jgnext',
                'username': 'JGNEXT Bot'
            },
            'documentation_url': 'https://api.slack.com/'
        },
        {
            'name': 'Discord Bot',
            'category': 'communication',
            'integration_type': 'discord',
            'description': 'Integração com Discord para bot e notificações',
            'config_template': {
                'bot_token': 'your-bot-token',
                'webhook_url': 'https://discord.com/api/webhooks/...',
                'guild_id': 'your-server-id',
                'default_channel_id': 'channel-id',
                'bot_prefix': '!'
            },
            'required_fields': ['bot_token'],
            'optional_fields': ['webhook_url', 'guild_id', 'default_channel_id', 'bot_prefix'],
            'example_config': {
                'bot_token': 'ODc1...',
                'guild_id': '123456789',
                'bot_prefix': '!'
            },
            'documentation_url': 'https://discord.com/developers/docs'
        },
        {
            'name': 'Zoom Meetings',
            'category': 'communication',
            'integration_type': 'zoom',
            'description': 'Integração com Zoom para criação e gerenciamento de reuniões',
            'config_template': {
                'api_key': 'your-api-key',
                'api_secret': 'your-api-secret',
                'jwt_token': 'your-jwt-token',
                'default_duration': 60,
                'auto_recording': False,
                'waiting_room': True
            },
            'required_fields': ['jwt_token'],
            'optional_fields': ['api_key', 'api_secret', 'default_duration', 'auto_recording', 'waiting_room'],
            'example_config': {
                'jwt_token': 'eyJ0eXAiOiJKV1Q...',
                'default_duration': 60,
                'waiting_room': True
            },
            'documentation_url': 'https://marketplace.zoom.us/docs/api-reference/zoom-api'
        },
        {
            'name': 'Twilio SMS',
            'category': 'communication',
            'integration_type': 'twilio',
            'description': 'Integração com Twilio para envio de SMS e chamadas',
            'config_template': {
                'account_sid': 'your-account-sid',
                'auth_token': 'your-auth-token',
                'phone_number': '+1234567890',
                'webhook_url': 'https://your-app.com/webhooks/twilio',
                'message_service_sid': 'your-service-sid'
            },
            'required_fields': ['account_sid', 'auth_token', 'phone_number'],
            'optional_fields': ['webhook_url', 'message_service_sid'],
            'example_config': {
                'account_sid': 'AC123...',
                'auth_token': 'abc123...',
                'phone_number': '+5511999999999'
            },
            'documentation_url': 'https://www.twilio.com/docs'
        },
        {
            'name': 'AWS S3 Storage',
            'category': 'file_storage',
            'integration_type': 'aws_s3',
            'description': 'Integração com Amazon S3 para armazenamento de arquivos',
            'config_template': {
                'access_key_id': 'your-access-key',
                'secret_access_key': 'your-secret-key',
                'bucket_name': 'your-bucket',
                'region': 'us-east-1',
                'endpoint_url': None,
                'public_read': False
            },
            'required_fields': ['access_key_id', 'secret_access_key', 'bucket_name'],
            'optional_fields': ['region', 'endpoint_url', 'public_read'],
            'example_config': {
                'access_key_id': 'AKIA...',
                'secret_access_key': 'abc123...',
                'bucket_name': 'my-jgnext-bucket',
                'region': 'us-east-1'
            },
            'documentation_url': 'https://docs.aws.amazon.com/s3/'
        }
    ]
    
    print("🔧 Criando templates de integrações...")
    
    for template in templates:
        try:
            cursor.execute('''
                INSERT OR REPLACE INTO integration_templates
                (name, category, integration_type, description, config_template, 
                 required_fields, optional_fields, example_config, documentation_url)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                template['name'],
                template['category'], 
                template['integration_type'],
                template['description'],
                json.dumps(template['config_template']),
                json.dumps(template['required_fields']),
                json.dumps(template['optional_fields']),
                json.dumps(template['example_config']),
                template['documentation_url']
            ))
            
            print(f"   ✅ Template '{template['name']}' criado")
            
        except Exception as e:
            print(f"   ❌ Erro ao criar template '{template['name']}': {e}")
    
    # Criar tabela de integrações se não existir
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS integrations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name VARCHAR(100) NOT NULL UNIQUE,
            type VARCHAR(50) NOT NULL,
            status VARCHAR(20) DEFAULT 'inactive',
            config TEXT,
            api_key_encrypted TEXT,
            last_sync DATETIME,
            error_count INTEGER DEFAULT 0,
            error_message TEXT,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Criar outras tabelas relacionadas
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS integration_webhooks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            integration_id INTEGER NOT NULL,
            name VARCHAR(100) NOT NULL,
            url VARCHAR(500) NOT NULL,
            events TEXT,
            secret VARCHAR(255),
            active BOOLEAN DEFAULT 1,
            last_triggered DATETIME,
            trigger_count INTEGER DEFAULT 0,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (integration_id) REFERENCES integrations (id)
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS integration_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            integration_id INTEGER NOT NULL,
            operation VARCHAR(100) NOT NULL,
            status VARCHAR(20) NOT NULL,
            message TEXT,
            request_data TEXT,
            response_data TEXT,
            execution_time REAL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (integration_id) REFERENCES integrations (id)
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS integration_workflows (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name VARCHAR(100) NOT NULL,
            description TEXT,
            source_integration_id INTEGER NOT NULL,
            target_integration_id INTEGER NOT NULL,
            trigger_events TEXT,
            conditions TEXT,
            actions TEXT,
            active BOOLEAN DEFAULT 1,
            execution_count INTEGER DEFAULT 0,
            last_execution DATETIME,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (source_integration_id) REFERENCES integrations (id),
            FOREIGN KEY (target_integration_id) REFERENCES integrations (id)
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS workflow_executions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            workflow_id INTEGER NOT NULL,
            trigger_event VARCHAR(100) NOT NULL,
            input_data TEXT,
            output_data TEXT,
            status VARCHAR(20) NOT NULL,
            error_message TEXT,
            execution_time REAL,
            started_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            completed_at DATETIME,
            FOREIGN KEY (workflow_id) REFERENCES integration_workflows (id)
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS api_usage (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            integration_id INTEGER NOT NULL,
            endpoint VARCHAR(200) NOT NULL,
            method VARCHAR(10) NOT NULL,
            requests_count INTEGER DEFAULT 0,
            total_execution_time REAL DEFAULT 0.0,
            success_count INTEGER DEFAULT 0,
            error_count INTEGER DEFAULT 0,
            last_request DATETIME,
            date DATE DEFAULT CURRENT_DATE,
            FOREIGN KEY (integration_id) REFERENCES integrations (id)
        )
    ''')
    
    conn.commit()
    
    # Verificar quantos templates foram criados
    cursor.execute("SELECT COUNT(*) FROM integration_templates")
    total_templates = cursor.fetchone()[0]
    
    print(f"\n✅ {total_templates} templates de integrações criados com sucesso!")
    
    # Listar templates criados
    cursor.execute("SELECT name, integration_type, category FROM integration_templates ORDER BY category, name")
    templates_list = cursor.fetchall()
    
    print("\n📋 Templates disponíveis:")
    current_category = None
    for name, integration_type, category in templates_list:
        if category != current_category:
            current_category = category
            print(f"\n📁 {category.upper()}")
        print(f"   • {name} ({integration_type})")
    
    conn.close()


def create_example_integrations():
    """Cria exemplos de integrações configuradas"""
    
    conn = sqlite3.connect('instance/jgnext.db')
    cursor = conn.cursor()
    
    example_integrations = [
        {
            'name': 'JGNEXT Supabase',
            'type': 'supabase',
            'status': 'inactive',
            'config': {
                'url': 'https://your-project.supabase.co',
                'anon_key': 'configurar-sua-chave',
                'auth_enabled': True
            }
        },
        {
            'name': 'JGNEXT GitHub',
            'type': 'github', 
            'status': 'inactive',
            'config': {
                'token': 'configurar-seu-token',
                'username': 'seu-usuario',
                'events': ['push', 'issues']
            }
        },
        {
            'name': 'JGNEXT Firebase',
            'type': 'firebase',
            'status': 'inactive',
            'config': {
                'project_id': 'seu-projeto-firebase',
                'api_key': 'configurar-sua-api-key',
                'fcm_enabled': True
            }
        }
    ]
    
    print("\n🔧 Criando exemplos de integrações...")
    
    for integration in example_integrations:
        try:
            cursor.execute('''
                INSERT OR IGNORE INTO integrations
                (name, type, status, config)
                VALUES (?, ?, ?, ?)
            ''', (
                integration['name'],
                integration['type'],
                integration['status'],
                json.dumps(integration['config'])
            ))
            
            print(f"   ✅ Integração '{integration['name']}' criada")
            
        except Exception as e:
            print(f"   ❌ Erro ao criar integração '{integration['name']}': {e}")
    
    conn.commit()
    conn.close()
    
    print("✅ Exemplos de integrações criados!")


if __name__ == "__main__":
    print("🚀 Configurando sistema de integrações JGNEXT...")
    create_integration_templates()
    create_example_integrations()
    print("\n🎉 Sistema de integrações configurado com sucesso!")
    print("\n📖 Para usar:")
    print("   1. Configure suas chaves de API nas integrações")
    print("   2. Ative as integrações desejadas")
    print("   3. Use os endpoints da API para interagir")
    print("   4. Configure workflows para automação")
