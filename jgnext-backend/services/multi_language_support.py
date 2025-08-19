"""
🌐 JGNEXT - SUPORTE MULTI-LINGUAGEM
===================================

Sistema extensível para suporte a múltiplas linguagens de programação
"""

import os
import json
import subprocess
import tempfile
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from abc import ABC, abstractmethod

@dataclass
class LanguageConfig:
    """Configuração de linguagem de programação"""
    name: str
    extensions: List[str]
    template_files: Dict[str, str]
    dependencies: Dict[str, str]
    build_commands: List[str]
    run_commands: List[str]
    test_commands: List[str]
    package_managers: List[str]
    frameworks: List[str]

class LanguageSupport(ABC):
    """Interface base para suporte a linguagens"""
    
    @abstractmethod
    def create_project(self, name: str, template: str, config: Dict[str, Any]) -> Dict[str, Any]:
        pass
    
    @abstractmethod
    def install_dependencies(self, project_path: str, dependencies: List[str]) -> Dict[str, Any]:
        pass
    
    @abstractmethod
    def build_project(self, project_path: str) -> Dict[str, Any]:
        pass
    
    @abstractmethod
    def run_project(self, project_path: str, args: List[str] = None) -> Dict[str, Any]:
        pass
    
    @abstractmethod
    def test_project(self, project_path: str) -> Dict[str, Any]:
        pass

class PythonSupport(LanguageSupport):
    """Suporte completo para Python"""
    
    def create_project(self, name: str, template: str, config: Dict[str, Any]) -> Dict[str, Any]:
        """Cria projeto Python"""
        
        try:
            templates = {
                'basic': {
                    'main.py': '''#!/usr/bin/env python3
"""
{name} - Projeto Python
"""

def main():
    print("Hello, {name}!")
    
if __name__ == "__main__":
    main()
''',
                    'requirements.txt': '''# Dependências do projeto
requests>=2.28.0
''',
                    'README.md': '''# {name}

Projeto Python criado com JGNEXT.

## Instalação

```bash
pip install -r requirements.txt
```

## Uso

```bash
python main.py
```
''',
                    '.gitignore': '''__pycache__/
*.py[cod]
*$py.class
*.so
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg
MANIFEST
.env
venv/
env/
'''
                },
                'flask': {
                    'app.py': '''from flask import Flask, jsonify

app = Flask(__name__)

@app.route('/')
def home():
    return jsonify({{"message": "Hello from {name}!"}})

@app.route('/api/status')
def status():
    return jsonify({{"status": "ok", "app": "{name}"}})

if __name__ == '__main__':
    app.run(debug=True)
''',
                    'requirements.txt': '''Flask>=2.3.0
python-dotenv>=1.0.0
''',
                    'README.md': '''# {name}

API Flask criada com JGNEXT.

## Instalação

```bash
pip install -r requirements.txt
```

## Uso

```bash
python app.py
```
'''
                },
                'fastapi': {
                    'main.py': '''from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="{name}", version="1.0.0")

class Message(BaseModel):
    message: str

@app.get("/")
async def root():
    return {{"message": "Hello from {name}!"}}

@app.get("/api/status")
async def status():
    return {{"status": "ok", "app": "{name}"}}

@app.post("/api/echo")
async def echo(message: Message):
    return {{"echo": message.message}}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
''',
                    'requirements.txt': '''fastapi>=0.104.0
uvicorn[standard]>=0.24.0
pydantic>=2.5.0
''',
                    'README.md': '''# {name}

API FastAPI criada com JGNEXT.

## Instalação

```bash
pip install -r requirements.txt
```

## Uso

```bash
python main.py
```

Acesse: http://localhost:8000/docs
'''
                }
            }
            
            if template not in templates:
                template = 'basic'
            
            files = {}
            for filename, content in templates[template].items():
                files[filename] = content.format(name=name)
            
            return {
                'success': True,
                'files': files,
                'template': template,
                'language': 'python'
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Erro ao criar projeto Python: {str(e)}'
            }
    
    def install_dependencies(self, project_path: str, dependencies: List[str]) -> Dict[str, Any]:
        """Instala dependências Python"""
        
        try:
            # Criar ambiente virtual se não existir
            venv_path = os.path.join(project_path, 'venv')
            if not os.path.exists(venv_path):
                subprocess.run(['python', '-m', 'venv', venv_path], check=True)
            
            # Ativar ambiente virtual e instalar dependências
            if os.name == 'nt':  # Windows
                pip_path = os.path.join(venv_path, 'Scripts', 'pip.exe')
            else:  # Unix/Linux
                pip_path = os.path.join(venv_path, 'bin', 'pip')
            
            cmd = [pip_path, 'install'] + dependencies
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            return {
                'success': result.returncode == 0,
                'output': result.stdout,
                'error': result.stderr if result.returncode != 0 else None
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Erro na instalação: {str(e)}'
            }
    
    def build_project(self, project_path: str) -> Dict[str, Any]:
        """Build projeto Python (validação de sintaxe)"""
        
        try:
            # Compilar todos os arquivos Python para verificar sintaxe
            python_files = []
            for root, dirs, files in os.walk(project_path):
                for file in files:
                    if file.endswith('.py'):
                        python_files.append(os.path.join(root, file))
            
            errors = []
            for file_path in python_files:
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        compile(f.read(), file_path, 'exec')
                except SyntaxError as e:
                    errors.append(f'{file_path}: {str(e)}')
            
            return {
                'success': len(errors) == 0,
                'files_checked': len(python_files),
                'errors': errors
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Erro no build: {str(e)}'
            }
    
    def run_project(self, project_path: str, args: List[str] = None) -> Dict[str, Any]:
        """Executa projeto Python"""
        
        try:
            # Determinar arquivo principal
            main_files = ['main.py', 'app.py', '__main__.py']
            main_file = None
            
            for filename in main_files:
                if os.path.exists(os.path.join(project_path, filename)):
                    main_file = filename
                    break
            
            if not main_file:
                return {
                    'success': False,
                    'error': 'Arquivo principal não encontrado'
                }
            
            # Executar
            cmd = ['python', main_file] + (args or [])
            result = subprocess.run(cmd, cwd=project_path, capture_output=True, text=True, timeout=30)
            
            return {
                'success': result.returncode == 0,
                'output': result.stdout,
                'error': result.stderr if result.returncode != 0 else None
            }
            
        except subprocess.TimeoutExpired:
            return {
                'success': False,
                'error': 'Timeout na execução (30s)'
            }
        except Exception as e:
            return {
                'success': False,
                'error': f'Erro na execução: {str(e)}'
            }
    
    def test_project(self, project_path: str) -> Dict[str, Any]:
        """Executa testes Python"""
        
        try:
            # Procurar por arquivos de teste
            test_files = []
            for root, dirs, files in os.walk(project_path):
                for file in files:
                    if file.startswith('test_') and file.endswith('.py'):
                        test_files.append(os.path.join(root, file))
            
            if not test_files:
                return {
                    'success': True,
                    'message': 'Nenhum teste encontrado',
                    'tests_run': 0
                }
            
            # Executar pytest se disponível, senão unittest
            try:
                result = subprocess.run(['pytest', '-v'] + test_files, 
                                      cwd=project_path, capture_output=True, text=True)
            except FileNotFoundError:
                result = subprocess.run(['python', '-m', 'unittest', 'discover', '-v'], 
                                      cwd=project_path, capture_output=True, text=True)
            
            return {
                'success': result.returncode == 0,
                'output': result.stdout,
                'error': result.stderr if result.returncode != 0 else None,
                'tests_run': len(test_files)
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Erro nos testes: {str(e)}'
            }

class NodeJSSupport(LanguageSupport):
    """Suporte completo para Node.js"""
    
    def create_project(self, name: str, template: str, config: Dict[str, Any]) -> Dict[str, Any]:
        """Cria projeto Node.js"""
        
        try:
            templates = {
                'basic': {
                    'index.js': '''const express = require('express');
const app = express();
const port = 3000;

app.use(express.json());

app.get('/', (req, res) => {
  res.json({ message: 'Hello from {name}!' });
});

app.get('/api/status', (req, res) => {
  res.json({ status: 'ok', app: '{name}' });
});

app.listen(port, () => {
  console.log(`{name} running at http://localhost:${{port}}`);
});
''',
                    'package.json': '''{
  "name": "{name}",
  "version": "1.0.0",
  "description": "Projeto Node.js criado com JGNEXT",
  "main": "index.js",
  "scripts": {
    "start": "node index.js",
    "dev": "nodemon index.js",
    "test": "jest"
  },
  "dependencies": {
    "express": "^4.18.2"
  },
  "devDependencies": {
    "nodemon": "^3.0.1",
    "jest": "^29.7.0"
  }
}
''',
                    'README.md': '''# {name}

Projeto Node.js criado com JGNEXT.

## Instalação

```bash
npm install
```

## Uso

```bash
npm start
```

## Desenvolvimento

```bash
npm run dev
```
''',
                    '.gitignore': '''node_modules/
npm-debug.log*
yarn-debug.log*
yarn-error.log*
.env
.env.local
.env.development.local
.env.test.local
.env.production.local
dist/
build/
'''
                },
                'react': {
                    'package.json': '''{
  "name": "{name}",
  "version": "1.0.0",
  "description": "App React criado com JGNEXT",
  "main": "src/index.js",
  "scripts": {
    "start": "react-scripts start",
    "build": "react-scripts build",
    "test": "react-scripts test",
    "eject": "react-scripts eject"
  },
  "dependencies": {
    "react": "^18.2.0",
    "react-dom": "^18.2.0",
    "react-scripts": "5.0.1"
  },
  "browserslist": {
    "production": [
      ">0.2%",
      "not dead",
      "not op_mini all"
    ],
    "development": [
      "last 1 chrome version",
      "last 1 firefox version",
      "last 1 safari version"
    ]
  }
}
''',
                    'public/index.html': '''<!DOCTYPE html>
<html lang="pt-BR">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>{name}</title>
  </head>
  <body>
    <div id="root"></div>
  </body>
</html>
''',
                    'src/index.js': '''import React from 'react';
import ReactDOM from 'react-dom/client';
import App from './App';

const root = ReactDOM.createRoot(document.getElementById('root'));
root.render(<App />);
''',
                    'src/App.js': '''import React from 'react';
import './App.css';

function App() {
  return (
    <div className="App">
      <header className="App-header">
        <h1>Bem-vindo ao {name}</h1>
        <p>App React criado com JGNEXT!</p>
      </header>
    </div>
  );
}

export default App;
''',
                    'src/App.css': '''.App {
  text-align: center;
}

.App-header {
  background-color: #282c34;
  padding: 20px;
  color: white;
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
}
'''
                }
            }
            
            if template not in templates:
                template = 'basic'
            
            files = {}
            for filename, content in templates[template].items():
                files[filename] = content.format(name=name)
            
            return {
                'success': True,
                'files': files,
                'template': template,
                'language': 'nodejs'
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Erro ao criar projeto Node.js: {str(e)}'
            }
    
    def install_dependencies(self, project_path: str, dependencies: List[str]) -> Dict[str, Any]:
        """Instala dependências Node.js"""
        
        try:
            cmd = ['npm', 'install'] + dependencies
            result = subprocess.run(cmd, cwd=project_path, capture_output=True, text=True)
            
            return {
                'success': result.returncode == 0,
                'output': result.stdout,
                'error': result.stderr if result.returncode != 0 else None
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Erro na instalação: {str(e)}'
            }
    
    def build_project(self, project_path: str) -> Dict[str, Any]:
        """Build projeto Node.js"""
        
        try:
            result = subprocess.run(['npm', 'run', 'build'], 
                                  cwd=project_path, capture_output=True, text=True)
            
            return {
                'success': result.returncode == 0,
                'output': result.stdout,
                'error': result.stderr if result.returncode != 0 else None
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Erro no build: {str(e)}'
            }
    
    def run_project(self, project_path: str, args: List[str] = None) -> Dict[str, Any]:
        """Executa projeto Node.js"""
        
        try:
            result = subprocess.run(['npm', 'start'], 
                                  cwd=project_path, capture_output=True, text=True, timeout=30)
            
            return {
                'success': result.returncode == 0,
                'output': result.stdout,
                'error': result.stderr if result.returncode != 0 else None
            }
            
        except subprocess.TimeoutExpired:
            return {
                'success': False,
                'error': 'Timeout na execução (30s)'
            }
        except Exception as e:
            return {
                'success': False,
                'error': f'Erro na execução: {str(e)}'
            }
    
    def test_project(self, project_path: str) -> Dict[str, Any]:
        """Executa testes Node.js"""
        
        try:
            result = subprocess.run(['npm', 'test'], 
                                  cwd=project_path, capture_output=True, text=True)
            
            return {
                'success': result.returncode == 0,
                'output': result.stdout,
                'error': result.stderr if result.returncode != 0 else None
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Erro nos testes: {str(e)}'
            }

class MultiLanguageSupport:
    """Gerenciador de suporte a múltiplas linguagens"""
    
    def __init__(self):
        self.supported_languages = {
            'python': PythonSupport(),
            'nodejs': NodeJSSupport(),
            # Adicionar mais linguagens aqui
        }
        
        self.language_configs = self._initialize_configs()
    
    def _initialize_configs(self) -> Dict[str, LanguageConfig]:
        """Inicializa configurações das linguagens"""
        
        return {
            'python': LanguageConfig(
                name='Python',
                extensions=['.py', '.pyw'],
                template_files={'main.py': 'main.py', 'requirements.txt': 'requirements.txt'},
                dependencies={'pip': 'requirements.txt'},
                build_commands=['python -m py_compile {file}'],
                run_commands=['python {file}'],
                test_commands=['python -m pytest', 'python -m unittest'],
                package_managers=['pip', 'pipenv', 'poetry'],
                frameworks=['flask', 'django', 'fastapi', 'tornado']
            ),
            'nodejs': LanguageConfig(
                name='Node.js',
                extensions=['.js', '.ts', '.jsx', '.tsx'],
                template_files={'index.js': 'index.js', 'package.json': 'package.json'},
                dependencies={'npm': 'package.json', 'yarn': 'package.json'},
                build_commands=['npm run build'],
                run_commands=['node {file}', 'npm start'],
                test_commands=['npm test', 'yarn test'],
                package_managers=['npm', 'yarn', 'pnpm'],
                frameworks=['express', 'react', 'vue', 'angular', 'next']
            )
        }
    
    def get_supported_languages(self) -> Dict[str, Any]:
        """Retorna lista de linguagens suportadas"""
        
        languages = []
        for lang_id, config in self.language_configs.items():
            languages.append({
                'id': lang_id,
                'name': config.name,
                'extensions': config.extensions,
                'frameworks': config.frameworks,
                'package_managers': config.package_managers
            })
        
        return {
            'success': True,
            'languages': languages,
            'count': len(languages)
        }
    
    def create_project(self, language: str, name: str, template: str, config: Dict[str, Any] = None) -> Dict[str, Any]:
        """Cria projeto na linguagem especificada"""
        
        if language not in self.supported_languages:
            return {
                'success': False,
                'error': f'Linguagem {language} não suportada'
            }
        
        support = self.supported_languages[language]
        return support.create_project(name, template, config or {})
    
    def get_language_templates(self, language: str) -> Dict[str, Any]:
        """Retorna templates disponíveis para a linguagem"""
        
        templates = {
            'python': [
                {'id': 'basic', 'name': 'Projeto Básico', 'description': 'Projeto Python simples'},
                {'id': 'flask', 'name': 'API Flask', 'description': 'API REST com Flask'},
                {'id': 'fastapi', 'name': 'API FastAPI', 'description': 'API REST com FastAPI'}
            ],
            'nodejs': [
                {'id': 'basic', 'name': 'Projeto Básico', 'description': 'Servidor Express simples'},
                {'id': 'react', 'name': 'App React', 'description': 'Aplicação React'}
            ]
        }
        
        if language not in templates:
            return {
                'success': False,
                'error': f'Templates não disponíveis para {language}'
            }
        
        return {
            'success': True,
            'templates': templates[language]
        }
    
    def install_dependencies(self, language: str, project_path: str, dependencies: List[str]) -> Dict[str, Any]:
        """Instala dependências para o projeto"""
        
        if language not in self.supported_languages:
            return {
                'success': False,
                'error': f'Linguagem {language} não suportada'
            }
        
        support = self.supported_languages[language]
        return support.install_dependencies(project_path, dependencies)
    
    def build_project(self, language: str, project_path: str) -> Dict[str, Any]:
        """Faz build do projeto"""
        
        if language not in self.supported_languages:
            return {
                'success': False,
                'error': f'Linguagem {language} não suportada'
            }
        
        support = self.supported_languages[language]
        return support.build_project(project_path)
    
    def run_project(self, language: str, project_path: str, args: List[str] = None) -> Dict[str, Any]:
        """Executa o projeto"""
        
        if language not in self.supported_languages:
            return {
                'success': False,
                'error': f'Linguagem {language} não suportada'
            }
        
        support = self.supported_languages[language]
        return support.run_project(project_path, args)

# Instância global
multi_language = MultiLanguageSupport()

def get_multi_language_support():
    """Retorna instância do suporte multi-linguagem"""
    return multi_language
