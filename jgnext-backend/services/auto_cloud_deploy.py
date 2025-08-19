"""
☁️ JGNEXT - DEPLOY AUTOMÁTICO PARA CLOUD
=======================================

Sistema de deploy automático para múltiplos provedores cloud
"""

import os
import json
import yaml
import boto3
import subprocess
import tempfile
from datetime import datetime
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from azure.identity import DefaultAzureCredential
from azure.mgmt.containerinstance import ContainerInstanceManagementClient
from google.cloud import run_v2
from google.oauth2 import service_account

@dataclass
class DeploymentConfig:
    """Configuração de deployment"""
    project_name: str
    environment: str  # dev, staging, production
    provider: str     # aws, azure, gcp, vercel, netlify
    region: str
    instance_type: str
    auto_scaling: bool
    env_vars: Dict[str, str]
    custom_domain: str

@dataclass
class DeploymentResult:
    """Resultado do deployment"""
    deployment_id: str
    status: str
    url: str
    logs: List[str]
    metrics: Dict[str, Any]
    timestamp: str

class AWSDeployer:
    """Deployer para AWS"""
    
    def __init__(self, aws_access_key: str, aws_secret_key: str, region: str):
        self.session = boto3.Session(
            aws_access_key_id=aws_access_key,
            aws_secret_access_key=aws_secret_key,
            region_name=region
        )
        self.ec2 = self.session.client('ec2')
        self.ecs = self.session.client('ecs')
        self.lambda_client = self.session.client('lambda')
        self.s3 = self.session.client('s3')
    
    def deploy_container(self, config: DeploymentConfig, docker_image: str) -> DeploymentResult:
        """Deploy container para ECS"""
        
        try:
            # Criar cluster ECS se não existir
            cluster_name = f"jgnext-{config.project_name}-{config.environment}"
            
            try:
                self.ecs.create_cluster(clusterName=cluster_name)
            except Exception:
                pass  # Cluster já existe
            
            # Definir task definition
            task_definition = {
                'family': f"{config.project_name}-{config.environment}",
                'networkMode': 'awsvpc',
                'requiresCompatibilities': ['FARGATE'],
                'cpu': '256',
                'memory': '512',
                'executionRoleArn': self._get_execution_role_arn(),
                'containerDefinitions': [{
                    'name': config.project_name,
                    'image': docker_image,
                    'portMappings': [{
                        'containerPort': 8000,
                        'protocol': 'tcp'
                    }],
                    'environment': [
                        {'name': k, 'value': v} for k, v in config.env_vars.items()
                    ],
                    'logConfiguration': {
                        'logDriver': 'awslogs',
                        'options': {
                            'awslogs-group': f"/ecs/{config.project_name}",
                            'awslogs-region': config.region,
                            'awslogs-stream-prefix': 'ecs'
                        }
                    }
                }]
            }
            
            # Registrar task definition
            response = self.ecs.register_task_definition(**task_definition)
            task_def_arn = response['taskDefinition']['taskDefinitionArn']
            
            # Criar serviço
            service_name = f"{config.project_name}-{config.environment}-service"
            
            service_config = {
                'cluster': cluster_name,
                'serviceName': service_name,
                'taskDefinition': task_def_arn,
                'desiredCount': 1,
                'launchType': 'FARGATE',
                'networkConfiguration': {
                    'awsvpcConfiguration': {
                        'subnets': self._get_subnets(),
                        'securityGroups': self._get_security_groups(),
                        'assignPublicIp': 'ENABLED'
                    }
                }
            }
            
            if config.auto_scaling:
                service_config['desiredCount'] = 2
            
            try:
                self.ecs.create_service(**service_config)
            except Exception:
                # Atualizar serviço existente
                self.ecs.update_service(
                    cluster=cluster_name,
                    service=service_name,
                    taskDefinition=task_def_arn
                )
            
            deployment_id = f"aws-ecs-{uuid.uuid4().hex[:8]}"
            
            return DeploymentResult(
                deployment_id=deployment_id,
                status='deployed',
                url=f"http://{service_name}.{config.region}.elb.amazonaws.com",
                logs=[],
                metrics={},
                timestamp=datetime.now().isoformat()
            )
            
        except Exception as e:
            return DeploymentResult(
                deployment_id='',
                status='failed',
                url='',
                logs=[f"Erro: {str(e)}"],
                metrics={},
                timestamp=datetime.now().isoformat()
            )
    
    def deploy_lambda(self, config: DeploymentConfig, zip_file: bytes) -> DeploymentResult:
        """Deploy função Lambda"""
        
        try:
            function_name = f"{config.project_name}-{config.environment}"
            
            # Criar ou atualizar função
            try:
                response = self.lambda_client.create_function(
                    FunctionName=function_name,
                    Runtime='python3.9',
                    Role=self._get_lambda_execution_role(),
                    Handler='main.lambda_handler',
                    Code={'ZipFile': zip_file},
                    Environment={'Variables': config.env_vars},
                    Timeout=30,
                    MemorySize=128
                )
            except Exception:
                # Atualizar função existente
                self.lambda_client.update_function_code(
                    FunctionName=function_name,
                    ZipFile=zip_file
                )
                
                self.lambda_client.update_function_configuration(
                    FunctionName=function_name,
                    Environment={'Variables': config.env_vars}
                )
                
                response = self.lambda_client.get_function(FunctionName=function_name)
            
            # Criar URL de função se necessário
            try:
                url_response = self.lambda_client.create_function_url_config(
                    FunctionName=function_name,
                    AuthType='NONE',
                    Cors={
                        'AllowCredentials': False,
                        'AllowHeaders': ['*'],
                        'AllowMethods': ['*'],
                        'AllowOrigins': ['*']
                    }
                )
                function_url = url_response['FunctionUrl']
            except Exception:
                # URL já existe
                url_response = self.lambda_client.get_function_url_config(FunctionName=function_name)
                function_url = url_response['FunctionUrl']
            
            deployment_id = f"aws-lambda-{uuid.uuid4().hex[:8]}"
            
            return DeploymentResult(
                deployment_id=deployment_id,
                status='deployed',
                url=function_url,
                logs=[],
                metrics={},
                timestamp=datetime.now().isoformat()
            )
            
        except Exception as e:
            return DeploymentResult(
                deployment_id='',
                status='failed',
                url='',
                logs=[f"Erro: {str(e)}"],
                metrics={},
                timestamp=datetime.now().isoformat()
            )
    
    def deploy_static_site(self, config: DeploymentConfig, site_files: Dict[str, bytes]) -> DeploymentResult:
        """Deploy site estático para S3 + CloudFront"""
        
        try:
            bucket_name = f"jgnext-{config.project_name}-{config.environment}"
            
            # Criar bucket S3
            try:
                self.s3.create_bucket(
                    Bucket=bucket_name,
                    CreateBucketConfiguration={'LocationConstraint': config.region}
                )
            except Exception:
                pass  # Bucket já existe
            
            # Configurar bucket para hosting
            self.s3.put_bucket_website(
                Bucket=bucket_name,
                WebsiteConfiguration={
                    'IndexDocument': {'Suffix': 'index.html'},
                    'ErrorDocument': {'Key': 'error.html'}
                }
            )
            
            # Fazer upload dos arquivos
            for file_path, content in site_files.items():
                self.s3.put_object(
                    Bucket=bucket_name,
                    Key=file_path,
                    Body=content,
                    ContentType=self._get_content_type(file_path)
                )
            
            website_url = f"http://{bucket_name}.s3-website-{config.region}.amazonaws.com"
            deployment_id = f"aws-s3-{uuid.uuid4().hex[:8]}"
            
            return DeploymentResult(
                deployment_id=deployment_id,
                status='deployed',
                url=website_url,
                logs=[],
                metrics={},
                timestamp=datetime.now().isoformat()
            )
            
        except Exception as e:
            return DeploymentResult(
                deployment_id='',
                status='failed',
                url='',
                logs=[f"Erro: {str(e)}"],
                metrics={},
                timestamp=datetime.now().isoformat()
            )
    
    def _get_execution_role_arn(self) -> str:
        """Obtém ARN da role de execução ECS"""
        # Implementar lógica para obter/criar role
        return "arn:aws:iam::123456789012:role/ecsTaskExecutionRole"
    
    def _get_lambda_execution_role(self) -> str:
        """Obtém ARN da role de execução Lambda"""
        # Implementar lógica para obter/criar role
        return "arn:aws:iam::123456789012:role/lambda-execution-role"
    
    def _get_subnets(self) -> List[str]:
        """Obtém subnets disponíveis"""
        response = self.ec2.describe_subnets()
        return [subnet['SubnetId'] for subnet in response['Subnets'][:2]]
    
    def _get_security_groups(self) -> List[str]:
        """Obtém security groups"""
        response = self.ec2.describe_security_groups()
        return [sg['GroupId'] for sg in response['SecurityGroups'] if sg['GroupName'] == 'default'][:1]
    
    def _get_content_type(self, file_path: str) -> str:
        """Determina content type do arquivo"""
        extensions = {
            '.html': 'text/html',
            '.css': 'text/css',
            '.js': 'application/javascript',
            '.json': 'application/json',
            '.png': 'image/png',
            '.jpg': 'image/jpeg',
            '.jpeg': 'image/jpeg',
            '.gif': 'image/gif',
            '.svg': 'image/svg+xml'
        }
        
        ext = os.path.splitext(file_path)[1].lower()
        return extensions.get(ext, 'application/octet-stream')

class VercelDeployer:
    """Deployer para Vercel"""
    
    def __init__(self, vercel_token: str):
        self.token = vercel_token
        self.api_base = 'https://api.vercel.com'
    
    def deploy_project(self, config: DeploymentConfig, project_files: Dict[str, str]) -> DeploymentResult:
        """Deploy projeto para Vercel"""
        
        try:
            import requests
            import tarfile
            import io
            
            # Criar tarball dos arquivos
            tar_buffer = io.BytesIO()
            with tarfile.open(mode='w:gz', fileobj=tar_buffer) as tar:
                for file_path, content in project_files.items():
                    file_buffer = io.BytesIO(content.encode('utf-8'))
                    info = tarfile.TarInfo(name=file_path)
                    info.size = len(content.encode('utf-8'))
                    tar.addfile(info, file_buffer)
            
            tar_buffer.seek(0)
            
            # Upload para Vercel
            headers = {
                'Authorization': f'Bearer {self.token}',
                'Content-Type': 'application/tar+gzip'
            }
            
            response = requests.post(
                f'{self.api_base}/v13/deployments',
                headers=headers,
                data=tar_buffer.getvalue()
            )
            
            if response.status_code == 200:
                result = response.json()
                deployment_id = result['id']
                url = f"https://{result['url']}"
                
                return DeploymentResult(
                    deployment_id=deployment_id,
                    status='deployed',
                    url=url,
                    logs=[],
                    metrics={},
                    timestamp=datetime.now().isoformat()
                )
            else:
                return DeploymentResult(
                    deployment_id='',
                    status='failed',
                    url='',
                    logs=[f"Erro Vercel: {response.text}"],
                    metrics={},
                    timestamp=datetime.now().isoformat()
                )
                
        except Exception as e:
            return DeploymentResult(
                deployment_id='',
                status='failed',
                url='',
                logs=[f"Erro: {str(e)}"],
                metrics={},
                timestamp=datetime.now().isoformat()
            )

class AutoCloudDeploy:
    """Sistema de deploy automático para cloud"""
    
    def __init__(self):
        self.deployers = {}
        self.deployment_history = []
        self.webhooks = {}
        
    def configure_aws(self, access_key: str, secret_key: str, region: str = 'us-east-1'):
        """Configura deployer AWS"""
        self.deployers['aws'] = AWSDeployer(access_key, secret_key, region)
    
    def configure_vercel(self, token: str):
        """Configura deployer Vercel"""
        self.deployers['vercel'] = VercelDeployer(token)
    
    def deploy_project(self, config: DeploymentConfig, project_data: Dict[str, Any]) -> Dict[str, Any]:
        """Deploy projeto para o provedor especificado"""
        
        try:
            if config.provider not in self.deployers:
                return {
                    'success': False,
                    'error': f'Provedor {config.provider} não configurado'
                }
            
            deployer = self.deployers[config.provider]
            
            # Preparar projeto baseado no tipo
            deployment_type = project_data.get('type', 'web')
            
            if deployment_type == 'container':
                result = deployer.deploy_container(config, project_data['docker_image'])
            elif deployment_type == 'lambda':
                result = deployer.deploy_lambda(config, project_data['zip_file'])
            elif deployment_type == 'static':
                result = deployer.deploy_static_site(config, project_data['files'])
            elif deployment_type == 'web':
                result = deployer.deploy_project(config, project_data['files'])
            else:
                return {
                    'success': False,
                    'error': f'Tipo de deployment não suportado: {deployment_type}'
                }
            
            # Registrar no histórico
            self.deployment_history.append({
                'config': config,
                'result': result,
                'timestamp': datetime.now().isoformat()
            })
            
            return {
                'success': result.status == 'deployed',
                'deployment': result,
                'provider': config.provider
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Erro no deploy: {str(e)}'
            }
    
    def setup_auto_deploy(self, project_id: str, config: DeploymentConfig, 
                         git_webhook: Dict[str, Any]) -> Dict[str, Any]:
        """Configura deploy automático via webhook"""
        
        try:
            webhook_id = str(uuid.uuid4())
            
            self.webhooks[webhook_id] = {
                'project_id': project_id,
                'config': config,
                'git_webhook': git_webhook,
                'created_at': datetime.now().isoformat(),
                'status': 'active'
            }
            
            return {
                'success': True,
                'webhook_id': webhook_id,
                'webhook_url': f'/webhooks/deploy/{webhook_id}',
                'message': 'Auto-deploy configurado!'
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Erro ao configurar auto-deploy: {str(e)}'
            }
    
    def handle_git_webhook(self, webhook_id: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Processa webhook do Git para deploy automático"""
        
        try:
            if webhook_id not in self.webhooks:
                return {
                    'success': False,
                    'error': 'Webhook não encontrado'
                }
            
            webhook_config = self.webhooks[webhook_id]
            
            # Verificar se é push para branch principal
            if payload.get('ref') != 'refs/heads/main':
                return {
                    'success': True,
                    'message': 'Push não é para branch main, ignorando'
                }
            
            # Fazer download do código
            repo_url = payload['repository']['clone_url']
            project_files = self._download_repository(repo_url)
            
            # Executar deploy
            deploy_result = self.deploy_project(
                webhook_config['config'],
                {
                    'type': 'web',
                    'files': project_files
                }
            )
            
            return {
                'success': deploy_result['success'],
                'deployment': deploy_result.get('deployment'),
                'webhook_id': webhook_id
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Erro no webhook: {str(e)}'
            }
    
    def _download_repository(self, repo_url: str) -> Dict[str, str]:
        """Download do repositório via Git"""
        
        try:
            with tempfile.TemporaryDirectory() as temp_dir:
                # Clone repository
                subprocess.run(['git', 'clone', repo_url, temp_dir], check=True)
                
                # Ler todos os arquivos
                files = {}
                for root, dirs, filenames in os.walk(temp_dir):
                    # Ignorar .git
                    if '.git' in dirs:
                        dirs.remove('.git')
                    
                    for filename in filenames:
                        file_path = os.path.join(root, filename)
                        rel_path = os.path.relpath(file_path, temp_dir)
                        
                        try:
                            with open(file_path, 'r', encoding='utf-8') as f:
                                files[rel_path] = f.read()
                        except UnicodeDecodeError:
                            # Arquivo binário, pular
                            continue
                
                return files
                
        except Exception as e:
            raise Exception(f'Erro ao baixar repositório: {str(e)}')
    
    def get_deployment_status(self, deployment_id: str) -> Dict[str, Any]:
        """Verifica status de um deployment"""
        
        # Buscar no histórico
        for entry in self.deployment_history:
            if entry['result'].deployment_id == deployment_id:
                return {
                    'success': True,
                    'status': entry['result'].status,
                    'url': entry['result'].url,
                    'logs': entry['result'].logs,
                    'timestamp': entry['timestamp']
                }
        
        return {
            'success': False,
            'error': 'Deployment não encontrado'
        }
    
    def get_deployment_history(self, project_id: str = None) -> Dict[str, Any]:
        """Obtém histórico de deployments"""
        
        history = self.deployment_history
        
        if project_id:
            history = [entry for entry in history if entry['config'].project_name == project_id]
        
        return {
            'success': True,
            'deployments': history,
            'count': len(history)
        }
    
    def rollback_deployment(self, deployment_id: str) -> Dict[str, Any]:
        """Rollback de um deployment"""
        
        try:
            # Encontrar deployment anterior
            target_deployment = None
            for i, entry in enumerate(self.deployment_history):
                if entry['result'].deployment_id == deployment_id and i > 0:
                    target_deployment = self.deployment_history[i-1]
                    break
            
            if not target_deployment:
                return {
                    'success': False,
                    'error': 'Deployment anterior não encontrado'
                }
            
            # Re-deploy da versão anterior
            rollback_result = self.deploy_project(
                target_deployment['config'],
                {'type': 'rollback', 'deployment_id': deployment_id}
            )
            
            return {
                'success': rollback_result['success'],
                'rollback_deployment': rollback_result.get('deployment'),
                'message': 'Rollback executado!'
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Erro no rollback: {str(e)}'
            }

# Instância global
auto_cloud_deploy = AutoCloudDeploy()

def get_auto_cloud_deploy():
    """Retorna instância do sistema de deploy"""
    return auto_cloud_deploy
