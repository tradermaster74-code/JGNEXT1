"""
🔄 JGNEXT - INTEGRAÇÃO MULTI-PROVEDOR GIT
========================================

Sistema unificado para integração com múltiplos provedores Git
"""

import os
import json
import requests
import base64
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from dataclasses import dataclass

@dataclass
class GitProvider:
    """Configuração de provedor Git"""
    name: str
    api_base: str
    auth_type: str  # token, oauth, app
    endpoints: Dict[str, str]
    capabilities: List[str]

class MultiGitIntegration:
    """Gerenciador de integração com múltiplos provedores Git"""
    
    def __init__(self):
        self.providers = self._initialize_providers()
        self.active_connections = {}
        
    def _initialize_providers(self) -> Dict[str, GitProvider]:
        """Inicializa configurações dos provedores Git"""
        
        return {
            'github': GitProvider(
                name='GitHub',
                api_base='https://api.github.com',
                auth_type='token',
                endpoints={
                    'repos': '/user/repos',
                    'create_repo': '/user/repos',
                    'contents': '/repos/{owner}/{repo}/contents/{path}',
                    'commits': '/repos/{owner}/{repo}/commits',
                    'branches': '/repos/{owner}/{repo}/branches',
                    'pull_requests': '/repos/{owner}/{repo}/pulls',
                    'issues': '/repos/{owner}/{repo}/issues',
                    'webhooks': '/repos/{owner}/{repo}/hooks'
                },
                capabilities=['repositories', 'commits', 'branches', 'pull_requests', 'issues', 'webhooks', 'actions']
            ),
            'gitlab': GitProvider(
                name='GitLab',
                api_base='https://gitlab.com/api/v4',
                auth_type='token',
                endpoints={
                    'repos': '/projects',
                    'create_repo': '/projects',
                    'contents': '/projects/{id}/repository/files/{path}',
                    'commits': '/projects/{id}/repository/commits',
                    'branches': '/projects/{id}/repository/branches',
                    'merge_requests': '/projects/{id}/merge_requests',
                    'issues': '/projects/{id}/issues',
                    'webhooks': '/projects/{id}/hooks'
                },
                capabilities=['repositories', 'commits', 'branches', 'merge_requests', 'issues', 'webhooks', 'ci_cd']
            ),
            'bitbucket': GitProvider(
                name='Bitbucket',
                api_base='https://api.bitbucket.org/2.0',
                auth_type='app_password',
                endpoints={
                    'repos': '/repositories/{workspace}',
                    'create_repo': '/repositories/{workspace}/{repo_slug}',
                    'contents': '/repositories/{workspace}/{repo_slug}/src/{commit}/{path}',
                    'commits': '/repositories/{workspace}/{repo_slug}/commits',
                    'branches': '/repositories/{workspace}/{repo_slug}/refs/branches',
                    'pull_requests': '/repositories/{workspace}/{repo_slug}/pullrequests',
                    'issues': '/repositories/{workspace}/{repo_slug}/issues',
                    'webhooks': '/repositories/{workspace}/{repo_slug}/hooks'
                },
                capabilities=['repositories', 'commits', 'branches', 'pull_requests', 'issues', 'webhooks', 'pipelines']
            ),
            'azure_devops': GitProvider(
                name='Azure DevOps',
                api_base='https://dev.azure.com/{organization}/_apis',
                auth_type='pat',
                endpoints={
                    'repos': '/git/repositories',
                    'create_repo': '/git/repositories',
                    'contents': '/git/repositories/{repositoryId}/items',
                    'commits': '/git/repositories/{repositoryId}/commits',
                    'branches': '/git/repositories/{repositoryId}/refs',
                    'pull_requests': '/git/repositories/{repositoryId}/pullrequests',
                    'work_items': '/wit/workitems',
                    'webhooks': '/hooks/subscriptions'
                },
                capabilities=['repositories', 'commits', 'branches', 'pull_requests', 'work_items', 'webhooks', 'pipelines']
            ),
            'gitea': GitProvider(
                name='Gitea',
                api_base='https://{instance}/api/v1',
                auth_type='token',
                endpoints={
                    'repos': '/user/repos',
                    'create_repo': '/user/repos',
                    'contents': '/repos/{owner}/{repo}/contents/{filepath}',
                    'commits': '/repos/{owner}/{repo}/commits',
                    'branches': '/repos/{owner}/{repo}/branches',
                    'pull_requests': '/repos/{owner}/{repo}/pulls',
                    'issues': '/repos/{owner}/{repo}/issues',
                    'webhooks': '/repos/{owner}/{repo}/hooks'
                },
                capabilities=['repositories', 'commits', 'branches', 'pull_requests', 'issues', 'webhooks']
            )
        }
    
    def connect_provider(self, provider_name: str, credentials: Dict[str, Any]) -> Dict[str, Any]:
        """Conecta a um provedor Git específico"""
        
        try:
            if provider_name not in self.providers:
                return {
                    'success': False,
                    'error': f'Provedor {provider_name} não suportado'
                }
            
            provider = self.providers[provider_name]
            
            # Configurar autenticação
            headers = self._get_auth_headers(provider, credentials)
            
            # Testar conexão
            test_url = f"{provider.api_base}{provider.endpoints['repos']}"
            response = requests.get(test_url, headers=headers)
            
            if response.status_code == 200:
                self.active_connections[provider_name] = {
                    'provider': provider,
                    'credentials': credentials,
                    'headers': headers,
                    'connected_at': datetime.now().isoformat(),
                    'last_used': datetime.now().isoformat()
                }
                
                return {
                    'success': True,
                    'provider': provider_name,
                    'capabilities': provider.capabilities,
                    'message': f'Conectado ao {provider.name} com sucesso!'
                }
            else:
                return {
                    'success': False,
                    'error': f'Falha na autenticação: {response.status_code}'
                }
                
        except Exception as e:
            return {
                'success': False,
                'error': f'Erro na conexão: {str(e)}'
            }
    
    def _get_auth_headers(self, provider: GitProvider, credentials: Dict[str, Any]) -> Dict[str, str]:
        """Gera headers de autenticação para o provedor"""
        
        headers = {
            'Accept': 'application/json',
            'Content-Type': 'application/json'
        }
        
        if provider.auth_type == 'token':
            if provider.name == 'GitHub':
                headers['Authorization'] = f"token {credentials['token']}"
            elif provider.name == 'GitLab':
                headers['Private-Token'] = credentials['token']
            elif provider.name == 'Gitea':
                headers['Authorization'] = f"token {credentials['token']}"
                
        elif provider.auth_type == 'pat':  # Personal Access Token
            auth_string = base64.b64encode(f":{credentials['pat']}".encode()).decode()
            headers['Authorization'] = f"Basic {auth_string}"
            
        elif provider.auth_type == 'app_password':
            auth_string = base64.b64encode(f"{credentials['username']}:{credentials['app_password']}".encode()).decode()
            headers['Authorization'] = f"Basic {auth_string}"
        
        return headers
    
    def create_repository(self, provider_name: str, repo_config: Dict[str, Any]) -> Dict[str, Any]:
        """Cria repositório no provedor especificado"""
        
        try:
            if provider_name not in self.active_connections:
                return {
                    'success': False,
                    'error': f'Não conectado ao {provider_name}'
                }
            
            connection = self.active_connections[provider_name]
            provider = connection['provider']
            
            # Preparar payload baseado no provedor
            payload = self._prepare_repo_payload(provider_name, repo_config)
            
            # Fazer requisição
            url = f"{provider.api_base}{provider.endpoints['create_repo']}"
            response = requests.post(url, headers=connection['headers'], json=payload)
            
            if response.status_code in [200, 201]:
                repo_data = response.json()
                return {
                    'success': True,
                    'repository': repo_data,
                    'clone_url': self._extract_clone_url(provider_name, repo_data),
                    'web_url': self._extract_web_url(provider_name, repo_data)
                }
            else:
                return {
                    'success': False,
                    'error': f'Erro ao criar repositório: {response.status_code} - {response.text}'
                }
                
        except Exception as e:
            return {
                'success': False,
                'error': f'Erro na criação: {str(e)}'
            }
    
    def _prepare_repo_payload(self, provider_name: str, config: Dict[str, Any]) -> Dict[str, Any]:
        """Prepara payload específico para cada provedor"""
        
        base_config = {
            'name': config['name'],
            'description': config.get('description', ''),
            'private': config.get('private', False)
        }
        
        if provider_name == 'github':
            return {
                **base_config,
                'auto_init': config.get('auto_init', True),
                'gitignore_template': config.get('gitignore_template'),
                'license_template': config.get('license_template')
            }
            
        elif provider_name == 'gitlab':
            return {
                **base_config,
                'visibility': 'private' if config.get('private', False) else 'public',
                'initialize_with_readme': config.get('auto_init', True)
            }
            
        elif provider_name == 'bitbucket':
            return {
                **base_config,
                'is_private': config.get('private', False),
                'has_wiki': config.get('has_wiki', True),
                'has_issues': config.get('has_issues', True)
            }
            
        elif provider_name == 'azure_devops':
            return {
                'name': config['name'],
                'project': {'id': config.get('project_id')}
            }
            
        return base_config
    
    def _extract_clone_url(self, provider_name: str, repo_data: Dict[str, Any]) -> str:
        """Extrai URL de clone baseado no provedor"""
        
        if provider_name == 'github':
            return repo_data.get('clone_url')
        elif provider_name == 'gitlab':
            return repo_data.get('http_url_to_repo')
        elif provider_name == 'bitbucket':
            return repo_data.get('links', {}).get('clone', [{}])[0].get('href')
        elif provider_name == 'azure_devops':
            return repo_data.get('remoteUrl')
        
        return ''
    
    def _extract_web_url(self, provider_name: str, repo_data: Dict[str, Any]) -> str:
        """Extrai URL web baseado no provedor"""
        
        if provider_name == 'github':
            return repo_data.get('html_url')
        elif provider_name == 'gitlab':
            return repo_data.get('web_url')
        elif provider_name == 'bitbucket':
            return repo_data.get('links', {}).get('html', {}).get('href')
        elif provider_name == 'azure_devops':
            return repo_data.get('webUrl')
        
        return ''
    
    def push_code(self, provider_name: str, repo_info: Dict[str, Any], 
                  files: Dict[str, str], commit_message: str) -> Dict[str, Any]:
        """Push código para repositório"""
        
        try:
            if provider_name not in self.active_connections:
                return {
                    'success': False,
                    'error': f'Não conectado ao {provider_name}'
                }
            
            connection = self.active_connections[provider_name]
            
            # Implementar push específico por provedor
            if provider_name in ['github', 'gitlab', 'gitea']:
                return self._push_via_api(provider_name, connection, repo_info, files, commit_message)
            else:
                return self._push_via_git(provider_name, connection, repo_info, files, commit_message)
                
        except Exception as e:
            return {
                'success': False,
                'error': f'Erro no push: {str(e)}'
            }
    
    def _push_via_api(self, provider_name: str, connection: Dict[str, Any], 
                      repo_info: Dict[str, Any], files: Dict[str, str], 
                      commit_message: str) -> Dict[str, Any]:
        """Push via API REST do provedor"""
        
        provider = connection['provider']
        headers = connection['headers']
        
        pushed_files = []
        
        for file_path, content in files.items():
            # Codificar conteúdo em base64
            content_encoded = base64.b64encode(content.encode()).decode()
            
            # Preparar payload
            payload = {
                'message': commit_message,
                'content': content_encoded
            }
            
            # URL específica do arquivo
            url = f"{provider.api_base}{provider.endpoints['contents']}".format(
                owner=repo_info['owner'],
                repo=repo_info['name'],
                path=file_path,
                id=repo_info.get('id'),
                filepath=file_path
            )
            
            response = requests.put(url, headers=headers, json=payload)
            
            if response.status_code in [200, 201]:
                pushed_files.append(file_path)
            else:
                return {
                    'success': False,
                    'error': f'Erro no push de {file_path}: {response.status_code}'
                }
        
        return {
            'success': True,
            'files_pushed': pushed_files,
            'commit_message': commit_message
        }
    
    def get_repositories(self, provider_name: str) -> Dict[str, Any]:
        """Lista repositórios do provedor"""
        
        try:
            if provider_name not in self.active_connections:
                return {
                    'success': False,
                    'error': f'Não conectado ao {provider_name}'
                }
            
            connection = self.active_connections[provider_name]
            provider = connection['provider']
            
            url = f"{provider.api_base}{provider.endpoints['repos']}"
            response = requests.get(url, headers=connection['headers'])
            
            if response.status_code == 200:
                repos = response.json()
                return {
                    'success': True,
                    'repositories': repos,
                    'count': len(repos) if isinstance(repos, list) else repos.get('total_count', 0)
                }
            else:
                return {
                    'success': False,
                    'error': f'Erro ao listar repositórios: {response.status_code}'
                }
                
        except Exception as e:
            return {
                'success': False,
                'error': f'Erro na listagem: {str(e)}'
            }
    
    def create_webhook(self, provider_name: str, repo_info: Dict[str, Any], 
                      webhook_url: str, events: List[str]) -> Dict[str, Any]:
        """Cria webhook no repositório"""
        
        try:
            if provider_name not in self.active_connections:
                return {
                    'success': False,
                    'error': f'Não conectado ao {provider_name}'
                }
            
            connection = self.active_connections[provider_name]
            provider = connection['provider']
            
            # Preparar payload do webhook
            payload = self._prepare_webhook_payload(provider_name, webhook_url, events)
            
            url = f"{provider.api_base}{provider.endpoints['webhooks']}".format(
                owner=repo_info['owner'],
                repo=repo_info['name'],
                id=repo_info.get('id')
            )
            
            response = requests.post(url, headers=connection['headers'], json=payload)
            
            if response.status_code in [200, 201]:
                return {
                    'success': True,
                    'webhook': response.json(),
                    'events': events
                }
            else:
                return {
                    'success': False,
                    'error': f'Erro ao criar webhook: {response.status_code}'
                }
                
        except Exception as e:
            return {
                'success': False,
                'error': f'Erro na criação do webhook: {str(e)}'
            }
    
    def _prepare_webhook_payload(self, provider_name: str, webhook_url: str, events: List[str]) -> Dict[str, Any]:
        """Prepara payload do webhook por provedor"""
        
        if provider_name == 'github':
            return {
                'config': {
                    'url': webhook_url,
                    'content_type': 'json'
                },
                'events': events,
                'active': True
            }
            
        elif provider_name == 'gitlab':
            return {
                'url': webhook_url,
                'push_events': 'push' in events,
                'merge_requests_events': 'merge_request' in events,
                'issues_events': 'issues' in events
            }
            
        elif provider_name == 'bitbucket':
            return {
                'description': 'JGNEXT Webhook',
                'url': webhook_url,
                'active': True,
                'events': events
            }
        
        return {}
    
    def get_connected_providers(self) -> Dict[str, Any]:
        """Retorna lista de provedores conectados"""
        
        connected = []
        for name, connection in self.active_connections.items():
            connected.append({
                'name': name,
                'display_name': connection['provider'].name,
                'capabilities': connection['provider'].capabilities,
                'connected_at': connection['connected_at'],
                'last_used': connection['last_used']
            })
        
        return {
            'success': True,
            'connected_providers': connected,
            'available_providers': list(self.providers.keys())
        }

# Instância global
multi_git = MultiGitIntegration()

def get_multi_git_integration():
    """Retorna instância do integrador multi-Git"""
    return multi_git
