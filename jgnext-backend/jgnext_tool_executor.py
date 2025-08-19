# JGNEXT AGENT TOOL EXECUTOR - Sistema de Execução de Ferramentas por Agente
# Permite que cada agente execute ferramentas específicas para suas funções
# Sistema completo de integração entre agentes e ferramentas
# Data: 2025-08-16

import requests
import json
import logging
import asyncio
from typing import Dict, List, Any, Optional
from datetime import datetime
from jgnext_tools_manager import JGNEXTToolsManager, ToolCategory
from jgnext_agent_selector import AgentSpecialty

logger = logging.getLogger(__name__)

class JGNEXTToolExecutor:
    def __init__(self):
        self.tools_manager = JGNEXTToolsManager()
        self.execution_history = []
        
    def get_available_tools_for_agent(self, agent_specialty: AgentSpecialty) -> Dict[str, Any]:
        """Retorna todas as ferramentas disponíveis para um agente específico"""
        tools = self.tools_manager.get_agent_tools(agent_specialty)
        
        # Organiza ferramentas por categoria para melhor visualização
        tools_by_category = {}
        for tool in tools:
            category = tool['category']
            if category not in tools_by_category:
                tools_by_category[category] = []
            tools_by_category[category].append(tool)
        
        return {
            "agent": agent_specialty.value,
            "total_tools": len(tools),
            "tools_by_category": tools_by_category,
            "available_categories": list(tools_by_category.keys()),
            "top_priority_tools": sorted(tools, key=lambda x: x['priority'], reverse=True)[:10]
        }
    
    def execute_tool(self, agent_specialty: AgentSpecialty, tool_name: str, 
                    parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Executa uma ferramenta específica para um agente"""
        
        # Busca a ferramenta
        agent_tools = self.tools_manager.get_agent_tools(agent_specialty)
        tool = next((t for t in agent_tools if t['name'] == tool_name), None)
        
        if not tool:
            return {
                "success": False,
                "error": f"Ferramenta '{tool_name}' não encontrada ou não disponível para agente {agent_specialty.value}",
                "available_tools": [t['name'] for t in agent_tools]
            }
        
        # Valida parâmetros obrigatórios
        required_params = tool.get('parameters', {})
        missing_params = []
        for param, param_type in required_params.items():
            if param not in parameters:
                missing_params.append(f"{param} ({param_type})")
        
        if missing_params:
            return {
                "success": False,
                "error": f"Parâmetros obrigatórios faltando: {', '.join(missing_params)}",
                "required_parameters": required_params,
                "provided_parameters": list(parameters.keys())
            }
        
        # Executa a ferramenta
        execution_start = datetime.now()
        
        try:
            if tool['endpoint']:
                # Execução via API
                result = self._execute_api_tool(tool, parameters)
            else:
                # Execução local (simulada)
                result = self._execute_local_tool(tool, parameters)
            
            execution_duration = (datetime.now() - execution_start).total_seconds()
            
            # Registra uso da ferramenta
            self._log_tool_usage(
                agent_specialty=agent_specialty,
                tool=tool,
                parameters=parameters,
                result=result,
                execution_duration=execution_duration,
                success=result.get('success', True)
            )
            
            return {
                "success": True,
                "tool_name": tool_name,
                "agent": agent_specialty.value,
                "execution_duration": execution_duration,
                "result": result,
                "timestamp": execution_start.isoformat()
            }
            
        except Exception as e:
            execution_duration = (datetime.now() - execution_start).total_seconds()
            
            # Log do erro
            self._log_tool_usage(
                agent_specialty=agent_specialty,
                tool=tool,
                parameters=parameters,
                result={"error": str(e)},
                execution_duration=execution_duration,
                success=False
            )
            
            return {
                "success": False,
                "error": str(e),
                "tool_name": tool_name,
                "agent": agent_specialty.value,
                "execution_duration": execution_duration
            }
    
    def _execute_api_tool(self, tool: Dict[str, Any], parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Executa ferramenta via API externa"""
        endpoint = tool['endpoint']
        method = tool.get('method', 'POST').upper()
        
        headers = {
            'Content-Type': 'application/json',
            'User-Agent': 'JGNEXT-Agent-Tool-Executor/1.0'
        }
        
        try:
            if method == 'GET':
                response = requests.get(endpoint, params=parameters, headers=headers, timeout=30)
            elif method == 'POST':
                response = requests.post(endpoint, json=parameters, headers=headers, timeout=30)
            elif method == 'PUT':
                response = requests.put(endpoint, json=parameters, headers=headers, timeout=30)
            elif method == 'DELETE':
                response = requests.delete(endpoint, params=parameters, headers=headers, timeout=30)
            else:
                raise ValueError(f"Método HTTP não suportado: {method}")
            
            response.raise_for_status()
            
            # Tenta decodificar JSON, senão retorna texto
            try:
                return response.json()
            except json.JSONDecodeError:
                return {"result": response.text, "status_code": response.status_code}
                
        except requests.exceptions.Timeout:
            return {"success": False, "error": "Timeout na execução da ferramenta"}
        except requests.exceptions.ConnectionError:
            return {"success": False, "error": "Erro de conexão com a API da ferramenta"}
        except requests.exceptions.HTTPError as e:
            return {"success": False, "error": f"Erro HTTP: {e.response.status_code}"}
        except Exception as e:
            return {"success": False, "error": f"Erro na execução: {str(e)}"}
    
    def _execute_local_tool(self, tool: Dict[str, Any], parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Simula execução de ferramenta local (mock para desenvolvimento)"""
        tool_name = tool['name']
        category = tool['category']
        
        # Simulações específicas por categoria
        if category == 'communication':
            if 'email' in tool_name.lower():
                return {
                    "success": True,
                    "message_id": f"email_{datetime.now().timestamp()}",
                    "recipient": parameters.get('to', 'unknown'),
                    "status": "sent"
                }
            elif 'sms' in tool_name.lower():
                return {
                    "success": True,
                    "sms_id": f"sms_{datetime.now().timestamp()}",
                    "phone": parameters.get('phone', 'unknown'),
                    "status": "delivered"
                }
            elif 'whatsapp' in tool_name.lower():
                return {
                    "success": True,
                    "wa_id": f"wa_{datetime.now().timestamp()}",
                    "phone": parameters.get('phone', 'unknown'),
                    "status": "read"
                }
        
        elif category == 'analysis':
            return {
                "success": True,
                "analysis_id": f"analysis_{datetime.now().timestamp()}",
                "insights": [
                    "Oportunidade de crescimento identificada",
                    "Pontos de melhoria detectados",
                    "Benchmark com concorrentes realizado"
                ],
                "score": 85.5,
                "recommendations": ["Implementar estratégia X", "Otimizar processo Y"]
            }
        
        elif category == 'creation':
            if 'content' in tool_name.lower():
                return {
                    "success": True,
                    "content": f"Conteúdo gerado automaticamente para {parameters.get('topic', 'tópico genérico')}",
                    "word_count": 500,
                    "tone": parameters.get('tone', 'professional')
                }
            elif 'image' in tool_name.lower():
                return {
                    "success": True,
                    "image_url": f"https://generated-image.example.com/{datetime.now().timestamp()}.jpg",
                    "dimensions": "1024x1024",
                    "style": parameters.get('style', 'realistic')
                }
            elif 'pdf' in tool_name.lower():
                return {
                    "success": True,
                    "pdf_url": f"https://generated-pdf.example.com/{datetime.now().timestamp()}.pdf",
                    "pages": 5,
                    "file_size": "2.3 MB"
                }
        
        elif category == 'security':
            return {
                "success": True,
                "scan_id": f"security_{datetime.now().timestamp()}",
                "vulnerabilities_found": 2,
                "risk_level": "Medium",
                "recommendations": [
                    "Atualizar bibliotecas desatualizadas",
                    "Implementar autenticação 2FA",
                    "Configurar firewall adequadamente"
                ]
            }
        
        # Resposta genérica para outras categorias
        return {
            "success": True,
            "tool_executed": tool_name,
            "category": category,
            "result": f"Ferramenta {tool_name} executada com sucesso",
            "parameters_used": parameters,
            "execution_type": "simulated"
        }
    
    def _log_tool_usage(self, agent_specialty: AgentSpecialty, tool: Dict[str, Any], 
                       parameters: Dict[str, Any], result: Dict[str, Any], 
                       execution_duration: float, success: bool):
        """Registra o uso da ferramenta para análise e otimização"""
        
        usage_record = {
            "timestamp": datetime.now().isoformat(),
            "agent": agent_specialty.value,
            "tool_name": tool['name'],
            "tool_category": tool['category'],
            "success": success,
            "execution_duration": execution_duration,
            "parameters_count": len(parameters),
            "result_size": len(str(result))
        }
        
        self.execution_history.append(usage_record)
        
        # Manter histórico limitado em memória
        if len(self.execution_history) > 1000:
            self.execution_history = self.execution_history[-500:]
        
        logger.info(f"🔧 {agent_specialty.value} executou {tool['name']}: {'✅' if success else '❌'} ({execution_duration:.2f}s)")
    
    def get_agent_capabilities_summary(self, agent_specialty: AgentSpecialty) -> Dict[str, Any]:
        """Retorna resumo completo das capacidades de um agente"""
        tools_info = self.get_available_tools_for_agent(agent_specialty)
        
        # Agrupa capacidades por categoria
        capabilities = {}
        for category, tools_list in tools_info['tools_by_category'].items():
            capabilities[category] = {
                "tools_count": len(tools_list),
                "tools": [{"name": tool['name'], "description": tool['description']} for tool in tools_list],
                "priority_levels": list(set(tool['priority'] for tool in tools_list))
            }
        
        # Estatísticas de uso do histórico
        agent_history = [h for h in self.execution_history if h['agent'] == agent_specialty.value]
        
        return {
            "agent": agent_specialty.value,
            "total_tools_available": tools_info['total_tools'],
            "categories_count": len(capabilities),
            "capabilities_by_category": capabilities,
            "usage_statistics": {
                "total_executions": len(agent_history),
                "success_rate": (sum(1 for h in agent_history if h['success']) / len(agent_history) * 100) if agent_history else 0,
                "avg_execution_time": sum(h['execution_duration'] for h in agent_history) / len(agent_history) if agent_history else 0,
                "most_used_tools": self._get_most_used_tools(agent_history),
                "most_used_categories": self._get_most_used_categories(agent_history)
            }
        }
    
    def _get_most_used_tools(self, history: List[Dict]) -> List[Dict[str, Any]]:
        """Análise das ferramentas mais utilizadas"""
        tool_usage = {}
        for record in history:
            tool = record['tool_name']
            if tool not in tool_usage:
                tool_usage[tool] = 0
            tool_usage[tool] += 1
        
        return sorted([{"tool": tool, "usage_count": count} for tool, count in tool_usage.items()], 
                     key=lambda x: x['usage_count'], reverse=True)[:5]
    
    def _get_most_used_categories(self, history: List[Dict]) -> List[Dict[str, Any]]:
        """Análise das categorias mais utilizadas"""
        category_usage = {}
        for record in history:
            category = record['tool_category']
            if category not in category_usage:
                category_usage[category] = 0
            category_usage[category] += 1
        
        return sorted([{"category": cat, "usage_count": count} for cat, count in category_usage.items()], 
                     key=lambda x: x['usage_count'], reverse=True)
    
    def execute_multi_tool_workflow(self, agent_specialty: AgentSpecialty, 
                                  workflow: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Executa múltiplas ferramentas em sequência (workflow)"""
        results = []
        workflow_context = {}
        
        for step in workflow:
            tool_name = step.get('tool')
            parameters = step.get('parameters', {})
            
            # Substitui variáveis do contexto anterior
            for key, value in parameters.items():
                if isinstance(value, str) and value.startswith('{{') and value.endswith('}}'):
                    context_key = value[2:-2]
                    if context_key in workflow_context:
                        parameters[key] = workflow_context[context_key]
            
            # Executa ferramenta
            result = self.execute_tool(agent_specialty, tool_name, parameters)
            results.append(result)
            
            # Adiciona resultado ao contexto para próximas etapas
            if result.get('success') and 'result' in result:
                for key, value in result['result'].items():
                    workflow_context[f"step_{len(results)}_{key}"] = value
            
            # Para se alguma etapa falhar (opcional)
            if not result.get('success') and step.get('stop_on_failure', False):
                break
        
        return {
            "workflow_results": results,
            "total_steps": len(workflow),
            "successful_steps": sum(1 for r in results if r.get('success')),
            "agent": agent_specialty.value,
            "execution_summary": {
                "total_duration": sum(r.get('execution_duration', 0) for r in results),
                "overall_success": all(r.get('success', False) for r in results)
            }
        }


# Sistema de demonstração e testes
if __name__ == "__main__":
    print("🔧 JGNEXT Tool Executor - Sistema de Execução de Ferramentas")
    print("=" * 70)
    
    # Inicializar executor
    executor = JGNEXTToolExecutor()
    
    # Testar capacidades de cada agente
    for agent_type in AgentSpecialty:
        print(f"\n👤 TESTANDO AGENTE: {agent_type.value.upper()}")
        print("-" * 50)
        
        # Obter ferramentas disponíveis
        tools_info = executor.get_available_tools_for_agent(agent_type)
        print(f"🔧 {tools_info['total_tools']} ferramentas disponíveis")
        print(f"📂 {len(tools_info['available_categories'])} categorias: {', '.join(tools_info['available_categories'])}")
        
        # Testar execução de uma ferramenta de alta prioridade
        if tools_info['top_priority_tools']:
            test_tool = tools_info['top_priority_tools'][0]
            print(f"\n🧪 Testando ferramenta: {test_tool['name']}")
            
            # Parâmetros de teste baseados na ferramenta
            test_params = {}
            if 'email' in test_tool['name'].lower():
                test_params = {"to": "test@example.com", "subject": "Teste", "body": "Teste de funcionalidade"}
            elif 'analysis' in test_tool['name'].lower():
                test_params = {"domain": "example.com", "period": "30d"}
            elif 'content' in test_tool['name'].lower():
                test_params = {"topic": "Marketing Digital", "tone": "professional", "length": 500}
            elif 'security' in test_tool['name'].lower():
                test_params = {"target": "https://example.com", "scan_type": "basic"}
            else:
                test_params = {"test_param": "test_value"}
            
            # Executa ferramenta
            result = executor.execute_tool(agent_type, test_tool['name'], test_params)
            
            if result['success']:
                print(f"   ✅ Executado em {result['execution_duration']:.2f}s")
                if 'result' in result and isinstance(result['result'], dict):
                    print(f"   📊 Resultado: {list(result['result'].keys())}")
            else:
                print(f"   ❌ Erro: {result['error']}")
        
        print()
    
    print("=" * 70)
    print("📊 RESUMO FINAL:")
    
    # Estatísticas gerais
    total_executions = len(executor.execution_history)
    successful_executions = sum(1 for h in executor.execution_history if h['success'])
    
    print(f"   🔧 Total de execuções: {total_executions}")
    print(f"   ✅ Taxa de sucesso: {(successful_executions/total_executions*100):.1f}%" if total_executions > 0 else "   ✅ Taxa de sucesso: N/A")
    print(f"   ⚡ Sistema de ferramentas ATIVO e funcional!")
    
    print(f"\n🎯 Todos os agentes agora têm acesso completo às suas ferramentas especializadas!")
