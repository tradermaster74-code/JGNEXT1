"""
🛒 JGNEXT - MARKETPLACE DE PLUGINS
==================================

Sistema de marketplace para plugins e extensões
"""

import os
import json
import uuid
import zipfile
import tempfile
import importlib.util
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, asdict
from extensions import db

@dataclass
class Plugin:
    """Estrutura de um plugin"""
    id: str
    name: str
    version: str
    description: str
    author: str
    category: str
    tags: List[str]
    price: float
    downloads: int
    rating: float
    created_at: str
    updated_at: str
    file_path: str
    dependencies: List[str]
    permissions: List[str]
    status: str  # active, inactive, pending, rejected

@dataclass
class PluginReview:
    """Review de um plugin"""
    id: str
    plugin_id: str
    user_id: str
    rating: int
    comment: str
    created_at: str

class PluginMarketplace:
    """Sistema de marketplace de plugins"""
    
    def __init__(self):
        self.plugins_dir = 'plugins'
        self.marketplace_db = 'marketplace.db'
        self._initialize_database()
        self._initialize_plugin_directory()
        
        # Categorias disponíveis
        self.categories = [
            'ai-tools', 'automation', 'database', 'deployment', 
            'development', 'integration', 'monitoring', 'security', 
            'testing', 'ui-ux', 'utilities', 'analytics'
        ]
    
    def _initialize_database(self):
        """Inicializa banco de dados do marketplace"""
        
        try:
            # Tabela de plugins
            db.engine.execute('''
                CREATE TABLE IF NOT EXISTS marketplace_plugins (
                    id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    version TEXT NOT NULL,
                    description TEXT,
                    author TEXT NOT NULL,
                    category TEXT NOT NULL,
                    tags TEXT,
                    price REAL DEFAULT 0.0,
                    downloads INTEGER DEFAULT 0,
                    rating REAL DEFAULT 0.0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    file_path TEXT,
                    dependencies TEXT,
                    permissions TEXT,
                    status TEXT DEFAULT 'pending'
                )
            ''')
            
            # Tabela de reviews
            db.engine.execute('''
                CREATE TABLE IF NOT EXISTS marketplace_reviews (
                    id TEXT PRIMARY KEY,
                    plugin_id TEXT NOT NULL,
                    user_id TEXT NOT NULL,
                    rating INTEGER NOT NULL,
                    comment TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (plugin_id) REFERENCES marketplace_plugins (id)
                )
            ''')
            
            # Tabela de instalações
            db.engine.execute('''
                CREATE TABLE IF NOT EXISTS marketplace_installations (
                    id TEXT PRIMARY KEY,
                    plugin_id TEXT NOT NULL,
                    user_id TEXT NOT NULL,
                    tenant_id TEXT NOT NULL,
                    installed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    status TEXT DEFAULT 'active',
                    FOREIGN KEY (plugin_id) REFERENCES marketplace_plugins (id)
                )
            ''')
            
            # Tabela de vendas
            db.engine.execute('''
                CREATE TABLE IF NOT EXISTS marketplace_sales (
                    id TEXT PRIMARY KEY,
                    plugin_id TEXT NOT NULL,
                    buyer_id TEXT NOT NULL,
                    seller_id TEXT NOT NULL,
                    amount REAL NOT NULL,
                    transaction_id TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (plugin_id) REFERENCES marketplace_plugins (id)
                )
            ''')
            
            print("✅ Banco de dados do marketplace inicializado!")
            
        except Exception as e:
            print(f"❌ Erro ao inicializar banco do marketplace: {str(e)}")
    
    def _initialize_plugin_directory(self):
        """Inicializa diretório de plugins"""
        
        if not os.path.exists(self.plugins_dir):
            os.makedirs(self.plugins_dir)
            print(f"✅ Diretório de plugins criado: {self.plugins_dir}")
    
    def submit_plugin(self, plugin_data: Dict[str, Any], plugin_file: bytes) -> Dict[str, Any]:
        """Submete um plugin para o marketplace"""
        
        try:
            # Validar dados do plugin
            validation = self._validate_plugin_data(plugin_data)
            if not validation['valid']:
                return {
                    'success': False,
                    'error': f'Dados inválidos: {validation["errors"]}'
                }
            
            # Gerar ID único
            plugin_id = str(uuid.uuid4())
            
            # Salvar arquivo do plugin
            file_path = os.path.join(self.plugins_dir, f"{plugin_id}.zip")
            with open(file_path, 'wb') as f:
                f.write(plugin_file)
            
            # Validar estrutura do plugin
            structure_validation = self._validate_plugin_structure(file_path)
            if not structure_validation['valid']:
                os.remove(file_path)
                return {
                    'success': False,
                    'error': f'Estrutura inválida: {structure_validation["errors"]}'
                }
            
            # Criar registro no banco
            now = datetime.now().isoformat()
            
            db.engine.execute('''
                INSERT INTO marketplace_plugins 
                (id, name, version, description, author, category, tags, price, 
                 file_path, dependencies, permissions, status, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                plugin_id,
                plugin_data['name'],
                plugin_data['version'],
                plugin_data.get('description', ''),
                plugin_data['author'],
                plugin_data['category'],
                json.dumps(plugin_data.get('tags', [])),
                plugin_data.get('price', 0.0),
                file_path,
                json.dumps(plugin_data.get('dependencies', [])),
                json.dumps(plugin_data.get('permissions', [])),
                'pending',
                now,
                now
            ))
            
            return {
                'success': True,
                'plugin_id': plugin_id,
                'status': 'pending',
                'message': 'Plugin submetido para aprovação!'
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Erro ao submeter plugin: {str(e)}'
            }
    
    def _validate_plugin_data(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Valida dados do plugin"""
        
        required_fields = ['name', 'version', 'author', 'category']
        errors = []
        
        for field in required_fields:
            if field not in data or not data[field]:
                errors.append(f'Campo obrigatório: {field}')
        
        if 'category' in data and data['category'] not in self.categories:
            errors.append(f'Categoria inválida. Opções: {", ".join(self.categories)}')
        
        if 'price' in data:
            try:
                price = float(data['price'])
                if price < 0:
                    errors.append('Preço não pode ser negativo')
            except ValueError:
                errors.append('Preço deve ser um número')
        
        return {
            'valid': len(errors) == 0,
            'errors': errors
        }
    
    def _validate_plugin_structure(self, file_path: str) -> Dict[str, Any]:
        """Valida estrutura do arquivo de plugin"""
        
        try:
            errors = []
            
            with zipfile.ZipFile(file_path, 'r') as zip_file:
                files = zip_file.namelist()
                
                # Verificar arquivos obrigatórios
                required_files = ['plugin.json', 'main.py']
                for required_file in required_files:
                    if required_file not in files:
                        errors.append(f'Arquivo obrigatório não encontrado: {required_file}')
                
                # Validar plugin.json
                if 'plugin.json' in files:
                    try:
                        plugin_json = json.loads(zip_file.read('plugin.json'))
                        
                        required_json_fields = ['name', 'version', 'entry_point']
                        for field in required_json_fields:
                            if field not in plugin_json:
                                errors.append(f'Campo obrigatório no plugin.json: {field}')
                                
                    except json.JSONDecodeError:
                        errors.append('plugin.json inválido')
                
                # Verificar se há código malicioso básico
                for file_name in files:
                    if file_name.endswith('.py'):
                        content = zip_file.read(file_name).decode('utf-8', errors='ignore')
                        
                        # Lista básica de padrões suspeitos
                        suspicious_patterns = [
                            'import os', 'import subprocess', '__import__',
                            'eval(', 'exec(', 'open(', 'file(',
                            'urllib', 'requests', 'socket'
                        ]
                        
                        for pattern in suspicious_patterns:
                            if pattern in content:
                                errors.append(f'Código potencialmente perigoso em {file_name}: {pattern}')
            
            return {
                'valid': len(errors) == 0,
                'errors': errors
            }
            
        except Exception as e:
            return {
                'valid': False,
                'errors': [f'Erro ao validar estrutura: {str(e)}']
            }
    
    def get_plugins(self, category: str = None, search: str = None, 
                    page: int = 1, limit: int = 20) -> Dict[str, Any]:
        """Lista plugins do marketplace"""
        
        try:
            # Construir query
            query = "SELECT * FROM marketplace_plugins WHERE status = 'active'"
            params = []
            
            if category:
                query += " AND category = ?"
                params.append(category)
            
            if search:
                query += " AND (name LIKE ? OR description LIKE ?)"
                params.extend([f"%{search}%", f"%{search}%"])
            
            query += " ORDER BY downloads DESC, rating DESC"
            query += f" LIMIT {limit} OFFSET {(page - 1) * limit}"
            
            result = db.engine.execute(query, params)
            plugins = []
            
            for row in result:
                plugin_dict = dict(row)
                plugin_dict['tags'] = json.loads(plugin_dict['tags'] or '[]')
                plugin_dict['dependencies'] = json.loads(plugin_dict['dependencies'] or '[]')
                plugin_dict['permissions'] = json.loads(plugin_dict['permissions'] or '[]')
                plugins.append(plugin_dict)
            
            # Contar total
            count_query = "SELECT COUNT(*) as total FROM marketplace_plugins WHERE status = 'active'"
            count_params = []
            
            if category:
                count_query += " AND category = ?"
                count_params.append(category)
            
            if search:
                count_query += " AND (name LIKE ? OR description LIKE ?)"
                count_params.extend([f"%{search}%", f"%{search}%"])
            
            total_result = db.engine.execute(count_query, count_params)
            total = total_result.fetchone()['total']
            
            return {
                'success': True,
                'plugins': plugins,
                'total': total,
                'page': page,
                'pages': (total + limit - 1) // limit
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Erro ao listar plugins: {str(e)}'
            }
    
    def get_plugin_details(self, plugin_id: str) -> Dict[str, Any]:
        """Obtém detalhes de um plugin específico"""
        
        try:
            # Buscar plugin
            result = db.engine.execute(
                "SELECT * FROM marketplace_plugins WHERE id = ?", 
                (plugin_id,)
            ).fetchone()
            
            if not result:
                return {
                    'success': False,
                    'error': 'Plugin não encontrado'
                }
            
            plugin = dict(result)
            plugin['tags'] = json.loads(plugin['tags'] or '[]')
            plugin['dependencies'] = json.loads(plugin['dependencies'] or '[]')
            plugin['permissions'] = json.loads(plugin['permissions'] or '[]')
            
            # Buscar reviews
            reviews_result = db.engine.execute(
                "SELECT * FROM marketplace_reviews WHERE plugin_id = ? ORDER BY created_at DESC", 
                (plugin_id,)
            )
            
            reviews = [dict(row) for row in reviews_result]
            
            return {
                'success': True,
                'plugin': plugin,
                'reviews': reviews
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Erro ao obter detalhes: {str(e)}'
            }
    
    def install_plugin(self, plugin_id: str, user_id: str, tenant_id: str) -> Dict[str, Any]:
        """Instala um plugin para um tenant"""
        
        try:
            # Verificar se plugin existe e está ativo
            plugin_result = db.engine.execute(
                "SELECT * FROM marketplace_plugins WHERE id = ? AND status = 'active'", 
                (plugin_id,)
            ).fetchone()
            
            if not plugin_result:
                return {
                    'success': False,
                    'error': 'Plugin não encontrado ou inativo'
                }
            
            plugin = dict(plugin_result)
            
            # Verificar se já está instalado
            existing = db.engine.execute(
                "SELECT * FROM marketplace_installations WHERE plugin_id = ? AND tenant_id = ? AND status = 'active'", 
                (plugin_id, tenant_id)
            ).fetchone()
            
            if existing:
                return {
                    'success': False,
                    'error': 'Plugin já está instalado'
                }
            
            # Processar pagamento se necessário
            if plugin['price'] > 0:
                payment_result = self._process_plugin_payment(plugin_id, user_id, plugin['price'])
                if not payment_result['success']:
                    return payment_result
            
            # Extrair e instalar plugin
            installation_result = self._extract_and_install_plugin(plugin['file_path'], tenant_id)
            if not installation_result['success']:
                return installation_result
            
            # Registrar instalação
            installation_id = str(uuid.uuid4())
            db.engine.execute('''
                INSERT INTO marketplace_installations 
                (id, plugin_id, user_id, tenant_id, installed_at, status)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                installation_id,
                plugin_id,
                user_id,
                tenant_id,
                datetime.now().isoformat(),
                'active'
            ))
            
            # Incrementar contador de downloads
            db.engine.execute(
                "UPDATE marketplace_plugins SET downloads = downloads + 1 WHERE id = ?",
                (plugin_id,)
            )
            
            return {
                'success': True,
                'installation_id': installation_id,
                'message': 'Plugin instalado com sucesso!'
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Erro na instalação: {str(e)}'
            }
    
    def _process_plugin_payment(self, plugin_id: str, user_id: str, amount: float) -> Dict[str, Any]:
        """Processa pagamento do plugin"""
        
        try:
            # Aqui você integraria com Stripe ou outro processador
            # Por agora, simular sucesso
            
            sale_id = str(uuid.uuid4())
            
            # Registrar venda
            db.engine.execute('''
                INSERT INTO marketplace_sales 
                (id, plugin_id, buyer_id, seller_id, amount, transaction_id, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (
                sale_id,
                plugin_id,
                user_id,
                'marketplace',  # Seller seria o autor do plugin
                amount,
                f'sim_{uuid.uuid4().hex[:8]}',
                datetime.now().isoformat()
            ))
            
            return {
                'success': True,
                'sale_id': sale_id
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Erro no pagamento: {str(e)}'
            }
    
    def _extract_and_install_plugin(self, file_path: str, tenant_id: str) -> Dict[str, Any]:
        """Extrai e instala plugin para um tenant"""
        
        try:
            # Criar diretório do tenant se não existir
            tenant_plugins_dir = os.path.join(self.plugins_dir, 'installed', tenant_id)
            if not os.path.exists(tenant_plugins_dir):
                os.makedirs(tenant_plugins_dir)
            
            # Extrair plugin
            with zipfile.ZipFile(file_path, 'r') as zip_file:
                zip_file.extractall(tenant_plugins_dir)
            
            # Carregar configuração do plugin
            plugin_json_path = os.path.join(tenant_plugins_dir, 'plugin.json')
            with open(plugin_json_path, 'r') as f:
                plugin_config = json.load(f)
            
            # Instalar dependências se especificadas
            if 'dependencies' in plugin_config:
                for dep in plugin_config['dependencies']:
                    # Instalar dependência (implementar conforme necessário)
                    pass
            
            return {
                'success': True,
                'installation_path': tenant_plugins_dir,
                'config': plugin_config
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Erro na extração: {str(e)}'
            }
    
    def uninstall_plugin(self, plugin_id: str, tenant_id: str) -> Dict[str, Any]:
        """Desinstala plugin de um tenant"""
        
        try:
            # Marcar como inativo
            db.engine.execute(
                "UPDATE marketplace_installations SET status = 'inactive' WHERE plugin_id = ? AND tenant_id = ?",
                (plugin_id, tenant_id)
            )
            
            # Remover arquivos (opcional - pode manter para reativação)
            tenant_plugins_dir = os.path.join(self.plugins_dir, 'installed', tenant_id)
            if os.path.exists(tenant_plugins_dir):
                import shutil
                shutil.rmtree(tenant_plugins_dir)
            
            return {
                'success': True,
                'message': 'Plugin desinstalado com sucesso!'
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Erro na desinstalação: {str(e)}'
            }
    
    def add_review(self, plugin_id: str, user_id: str, rating: int, comment: str) -> Dict[str, Any]:
        """Adiciona review para um plugin"""
        
        try:
            if rating < 1 or rating > 5:
                return {
                    'success': False,
                    'error': 'Rating deve ser entre 1 e 5'
                }
            
            # Verificar se usuário já fez review
            existing = db.engine.execute(
                "SELECT * FROM marketplace_reviews WHERE plugin_id = ? AND user_id = ?",
                (plugin_id, user_id)
            ).fetchone()
            
            if existing:
                return {
                    'success': False,
                    'error': 'Você já avaliou este plugin'
                }
            
            # Adicionar review
            review_id = str(uuid.uuid4())
            db.engine.execute('''
                INSERT INTO marketplace_reviews 
                (id, plugin_id, user_id, rating, comment, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                review_id,
                plugin_id,
                user_id,
                rating,
                comment,
                datetime.now().isoformat()
            ))
            
            # Atualizar rating médio do plugin
            avg_result = db.engine.execute(
                "SELECT AVG(rating) as avg_rating FROM marketplace_reviews WHERE plugin_id = ?",
                (plugin_id,)
            ).fetchone()
            
            avg_rating = avg_result['avg_rating']
            db.engine.execute(
                "UPDATE marketplace_plugins SET rating = ? WHERE id = ?",
                (avg_rating, plugin_id)
            )
            
            return {
                'success': True,
                'review_id': review_id,
                'message': 'Review adicionada com sucesso!'
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Erro ao adicionar review: {str(e)}'
            }
    
    def get_categories(self) -> Dict[str, Any]:
        """Retorna categorias disponíveis"""
        
        return {
            'success': True,
            'categories': self.categories
        }
    
    def get_user_plugins(self, user_id: str, tenant_id: str) -> Dict[str, Any]:
        """Lista plugins instalados para um usuário/tenant"""
        
        try:
            result = db.engine.execute('''
                SELECT p.*, i.installed_at, i.status as installation_status
                FROM marketplace_plugins p
                JOIN marketplace_installations i ON p.id = i.plugin_id
                WHERE i.user_id = ? AND i.tenant_id = ? AND i.status = 'active'
                ORDER BY i.installed_at DESC
            ''', (user_id, tenant_id))
            
            plugins = []
            for row in result:
                plugin_dict = dict(row)
                plugin_dict['tags'] = json.loads(plugin_dict['tags'] or '[]')
                plugins.append(plugin_dict)
            
            return {
                'success': True,
                'plugins': plugins
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Erro ao listar plugins do usuário: {str(e)}'
            }

# Instância global
plugin_marketplace = PluginMarketplace()

def get_plugin_marketplace():
    """Retorna instância do marketplace"""
    return plugin_marketplace
