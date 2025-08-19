"""
Serviço de Orquestração Multi-Agente
Coordena a execução de tarefas entre agentes especializados
"""
from models.agent import AIAgent
from models.agent_orchestrator import WorkflowTask, AgentCollaboration, ProjectWorkflow, TaskPriority, AgentRole
from extensions import db
from datetime import datetime, timedelta
import json
import logging

logger = logging.getLogger(__name__)

class AgentOrchestrator:
    """Orquestrador principal que coordena agentes como no MGX.dev"""
    
    # Definição dos agentes especializados (agentes existentes do JGNEXT)
    AGENT_ROLES = {
        AgentRole.TEAM_LEADER: {
            'name': 'Diego Martins',
            'responsibilities': ['coordenação', 'projetos', 'operações', 'processos'],
            'tools': ['projects', 'automation', 'collaboration', 'monitoring']
        },
        AgentRole.PRODUCT_MANAGER: {
            'name': 'Valen Torres',
            'responsibilities': ['inovação', 'estratégia', 'análise', 'tendências'],
            'tools': ['innovation', 'research', 'analysis', 'trends']
        },
        AgentRole.SYSTEM_ARCHITECT: {
            'name': 'Gabriel Silva',
            'responsibilities': ['integração', 'desenvolvimento', 'apis', 'sistemas'],
            'tools': ['integration', 'apis', 'sync', 'technical']
        },
        AgentRole.SOFTWARE_ENGINEER: {
            'name': 'Gabriel Silva',
            'responsibilities': ['desenvolvimento', 'coding', 'deploy', 'integração'],
            'tools': ['development', 'apis', 'integration', 'technical']
        },
        AgentRole.DATA_ANALYST: {
            'name': 'Valen Torres',
            'responsibilities': ['análise_dados', 'estratégia', 'insights', 'inovação'],
            'tools': ['analysis', 'innovation', 'research', 'insights']
        }
    }
    
    def __init__(self):
        # Mapeamento de agentes existentes para suas especialidades
        self.agent_specialties = {
            "Luna Salles": ["atendimento", "suporte", "relacionamento", "satisfacao", "cliente"],
            "Diego Martins": ["projetos", "operacoes", "processos", "automacao", "gestao"],
            "Valen Torres": ["inovacao", "estrategia", "tendencias", "analise", "pesquisa"],
            "Iris Mendel": ["marketing", "comunicacao", "campanhas", "conteudo", "midias"],
            "Humberto": ["administracao", "gestao", "usuarios", "compliance", "documentos"],
            "Gabriel Silva": ["integracao", "desenvolvimento", "apis", "sistemas", "tecnico"]
        }
        self.active_projects = {}
        
    def create_project_workflow(self, project_type: str, requirements: dict) -> str:
        """Cria um novo workflow de projeto baseado no tipo"""
        project_id = f"proj_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        # Define workflow baseado no tipo de projeto
        workflow_steps = self._get_workflow_template(project_type)
        
        # Cria tarefas iniciais
        tasks = []
        for step in workflow_steps:
            task = WorkflowTask(
                project_id=project_id,
                task_type=step['type'],
                description=step['description'],
                priority=TaskPriority[step.get('priority', 'MEDIUM')],
                estimated_duration=step.get('duration', 60),
                assigned_agent=step.get('assigned_agent'),
                input_data=json.dumps(requirements)
            )
            tasks.append(task)
            
        # Salva no banco
        for task in tasks:
            db.session.add(task)
        db.session.commit()
        
        # Inicia o workflow
        self._start_workflow(project_id)
        
        return project_id
    
    def _get_workflow_template(self, project_type: str) -> list:
        """Define templates de workflow por tipo de projeto usando agentes existentes"""
        workflows = {
            'website': [
                {'type': 'analysis', 'description': 'Análise de requisitos do website', 'assigned_agent': 'Valen Torres', 'priority': 'HIGH', 'duration': 30},
                {'type': 'design', 'description': 'Design da arquitetura do website', 'assigned_agent': 'Gabriel Silva', 'priority': 'HIGH', 'duration': 45},
                {'type': 'development', 'description': 'Desenvolvimento do website', 'assigned_agent': 'Gabriel Silva', 'priority': 'HIGH', 'duration': 120},
                {'type': 'testing', 'description': 'Testes e otimização', 'assigned_agent': 'Gabriel Silva', 'priority': 'MEDIUM', 'duration': 30},
                {'type': 'deploy', 'description': 'Deploy do website', 'assigned_agent': 'Gabriel Silva', 'priority': 'HIGH', 'duration': 15}
            ],
            'ecommerce': [
                {'type': 'analysis', 'description': 'Análise de requisitos de e-commerce', 'assigned_agent': 'Valen Torres', 'priority': 'HIGH', 'duration': 60},
                {'type': 'market_research', 'description': 'Pesquisa de mercado e concorrentes', 'assigned_agent': 'Valen Torres', 'priority': 'HIGH', 'duration': 45},
                {'type': 'design', 'description': 'Arquitetura de e-commerce', 'assigned_agent': 'Gabriel Silva', 'priority': 'HIGH', 'duration': 90},
                {'type': 'development', 'description': 'Desenvolvimento da loja online', 'assigned_agent': 'Gabriel Silva', 'priority': 'HIGH', 'duration': 180},
                {'type': 'payment_integration', 'description': 'Integração de pagamentos', 'assigned_agent': 'Gabriel Silva', 'priority': 'CRITICAL', 'duration': 60},
                {'type': 'testing', 'description': 'Testes completos do e-commerce', 'assigned_agent': 'Gabriel Silva', 'priority': 'HIGH', 'duration': 45},
                {'type': 'deploy', 'description': 'Deploy da loja', 'assigned_agent': 'Gabriel Silva', 'priority': 'HIGH', 'duration': 30}
            ],
            'dashboard': [
                {'type': 'analysis', 'description': 'Análise de requisitos de dados', 'assigned_agent': 'Valen Torres', 'priority': 'HIGH', 'duration': 45},
                {'type': 'data_modeling', 'description': 'Modelagem de dados', 'assigned_agent': 'Valen Torres', 'priority': 'HIGH', 'duration': 60},
                {'type': 'design', 'description': 'Design da interface do dashboard', 'assigned_agent': 'Gabriel Silva', 'priority': 'HIGH', 'duration': 45},
                {'type': 'development', 'description': 'Desenvolvimento do dashboard', 'assigned_agent': 'Gabriel Silva', 'priority': 'HIGH', 'duration': 120},
                {'type': 'visualization', 'description': 'Implementação de visualizações', 'assigned_agent': 'Valen Torres', 'priority': 'HIGH', 'duration': 75},
                {'type': 'testing', 'description': 'Testes e validação', 'assigned_agent': 'Gabriel Silva', 'priority': 'MEDIUM', 'duration': 30}
            ],
            'marketing_campaign': [
                {'type': 'strategy', 'description': 'Estratégia de marketing', 'assigned_agent': 'Iris Mendel', 'priority': 'HIGH', 'duration': 45},
                {'type': 'content_creation', 'description': 'Criação de conteúdo', 'assigned_agent': 'Iris Mendel', 'priority': 'HIGH', 'duration': 90},
                {'type': 'customer_feedback', 'description': 'Coleta de feedback', 'assigned_agent': 'Luna Salles', 'priority': 'MEDIUM', 'duration': 30}
            ],
            'customer_support': [
                {'type': 'ticket_analysis', 'description': 'Análise de tickets', 'assigned_agent': 'Luna Salles', 'priority': 'HIGH', 'duration': 30},
                {'type': 'process_optimization', 'description': 'Otimização de processos', 'assigned_agent': 'Diego Martins', 'priority': 'MEDIUM', 'duration': 60},
                {'type': 'documentation', 'description': 'Documentação de soluções', 'assigned_agent': 'Humberto', 'priority': 'LOW', 'duration': 45}
            ]
        }
        return workflows.get(project_type, workflows['website'])
    
    def _start_workflow(self, project_id: str):
        """Inicia a execução do workflow"""
        tasks = WorkflowTask.query.filter_by(project_id=project_id, status='pending').order_by(WorkflowTask.id).all()
        
        if not tasks:
            return
            
        # Inicia a primeira tarefa
        first_task = tasks[0]
        self.assign_task_to_agent(first_task.id)
        
    def assign_task_to_agent(self, task_id: int) -> dict:
        """Atribui uma tarefa ao agente mais adequado"""
        task = WorkflowTask.query.get(task_id)
        if not task:
            return {'error': 'Tarefa não encontrada'}
            
        # Determina o melhor agente para a tarefa
        best_agent = self._find_best_agent_for_task(task)
        
        if not best_agent:
            return {'error': 'Nenhum agente disponível'}
            
        # Atribui a tarefa
        task.assigned_agent_id = best_agent.id
        task.status = 'assigned'
        task.started_at = datetime.utcnow()
        
        db.session.commit()
        
        # Notifica o agente
        self._notify_agent_new_task(best_agent, task)
        
        return {
            'success': True,
            'task_id': task.id,
            'agent_id': best_agent.id,
            'agent_name': best_agent.name
        }
    
    def _find_best_agent_for_task(self, task: WorkflowTask) -> AIAgent:
        """Encontra o melhor agente para executar uma tarefa"""
        # Mapeia tipos de tarefa para roles de agente
        task_to_role = {
            'analysis': AgentRole.PRODUCT_MANAGER,
            'market_research': AgentRole.DATA_ANALYST,
            'design': AgentRole.SYSTEM_ARCHITECT,
            'development': AgentRole.SOFTWARE_ENGINEER,
            'data_modeling': AgentRole.DATA_ANALYST,
            'visualization': AgentRole.DATA_ANALYST,
            'testing': AgentRole.SOFTWARE_ENGINEER,
            'deploy': AgentRole.SOFTWARE_ENGINEER,
            'payment_integration': AgentRole.SOFTWARE_ENGINEER
        }
        
        required_role = task_to_role.get(task.task_type, AgentRole.TEAM_LEADER)
        
        # Busca agente com o role adequado e disponível
        agents = AIAgent.query.filter_by(
            type=required_role.value,
            status='ativo'
        ).all()
        
        if not agents:
            # Fallback: busca qualquer agente disponível
            agents = AIAgent.query.filter_by(status='ativo').all()
            
        # Seleciona o agente com menor carga de trabalho
        best_agent = None
        min_tasks = float('inf')
        
        for agent in agents:
            active_tasks = WorkflowTask.query.filter_by(
                assigned_agent_id=agent.id,
                status='in_progress'
            ).count()
            
            if active_tasks < min_tasks:
                min_tasks = active_tasks
                best_agent = agent
                
        return best_agent
    
    def _notify_agent_new_task(self, agent: AIAgent, task: WorkflowTask):
        """Notifica agente sobre nova tarefa"""
        # Aqui você pode implementar diferentes tipos de notificação
        # Por exemplo: webhook, queue, event bus, etc.
        
        notification_data = {
            'type': 'new_task',
            'agent_id': agent.id,
            'task_id': task.id,
            'task_description': task.description,
            'priority': task.priority.name if task.priority else 'MEDIUM',
            'input_data': json.loads(task.input_data) if task.input_data else {}
        }
        
        # Log da notificação
        logger.info(f"Notificando agente {agent.name} sobre tarefa {task.id}")
        
        return notification_data
    
    def complete_task(self, task_id: int, output_data: dict) -> dict:
        """Marca uma tarefa como completa e continua o workflow"""
        task = WorkflowTask.query.get(task_id)
        if not task:
            return {'error': 'Tarefa não encontrada'}
            
        # Atualiza a tarefa
        task.status = 'completed'
        task.completed_at = datetime.utcnow()
        task.output_data = json.dumps(output_data)
        
        if task.started_at:
            duration = (datetime.utcnow() - task.started_at).total_seconds() / 60
            task.actual_duration = int(duration)
            
        db.session.commit()
        
        # Verifica se há próximas tarefas
        self._check_next_tasks(task.project_id)
        
        return {'success': True, 'task_id': task.id}
    
    def _check_next_tasks(self, project_id: str):
        """Verifica e inicia próximas tarefas do projeto"""
        pending_tasks = WorkflowTask.query.filter_by(
            project_id=project_id,
            status='pending'
        ).order_by(WorkflowTask.id).limit(1).all()
        
        for task in pending_tasks:
            self.assign_task_to_agent(task.id)
    
    def get_project_status(self, project_id: str) -> dict:
        """Retorna status completo do projeto"""
        tasks = WorkflowTask.query.filter_by(project_id=project_id).all()
        
        if not tasks:
            return {'error': 'Projeto não encontrado'}
            
        total_tasks = len(tasks)
        completed_tasks = len([t for t in tasks if t.status == 'completed'])
        in_progress_tasks = len([t for t in tasks if t.status == 'in_progress'])
        failed_tasks = len([t for t in tasks if t.status == 'failed'])
        
        progress_percentage = (completed_tasks / total_tasks * 100) if total_tasks > 0 else 0
        
        return {
            'project_id': project_id,
            'total_tasks': total_tasks,
            'completed_tasks': completed_tasks,
            'in_progress_tasks': in_progress_tasks,
            'failed_tasks': failed_tasks,
            'progress_percentage': round(progress_percentage, 2),
            'status': 'completed' if completed_tasks == total_tasks else 'in_progress',
            'tasks': [task.to_dict() for task in tasks]
        }
    
    def enable_agent_collaboration(self, source_agent_id: int, target_agent_id: int, task_id: int, message: str, data: dict = None):
        """Permite colaboração entre agentes"""
        collaboration = AgentCollaboration(
            source_agent_id=source_agent_id,
            target_agent_id=target_agent_id,
            task_id=task_id,
            collaboration_type='consultation',
            message=message,
            data_shared=json.dumps(data) if data else None
        )
        
        db.session.add(collaboration)
        db.session.commit()
        
        return collaboration.id
