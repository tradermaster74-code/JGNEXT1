/**
 * 🚀 JGNEXT COCKPIT - Sistema de Conexão Frontend-Backend
 * Gerenciamento completo de APIs, WebSockets e atualizações em tempo real
 */

class JGNEXTCockpit {
    constructor() {
        this.baseURL = window.location.origin;
        this.wsConnection = null;
        this.updateInterval = null;
        this.currentAgent = null;
        this.isConnected = false;
        
        this.init();
    }

    // ============================================================================
    // 🔧 INICIALIZAÇÃO
    // ============================================================================
    
    async init() {
        console.log('🚀 Inicializando JGNEXT Cockpit...');
        
        try {
            await this.connectWebSocket();
            await this.loadInitialData();
            this.startRealtimeUpdates();
            this.setupEventListeners();
            
            console.log('✅ JGNEXT Cockpit inicializado com sucesso!');
            this.showNotification('Sistema conectado!', 'success');
        } catch (error) {
            console.error('❌ Erro na inicialização:', error);
            this.showNotification('Erro de conexão', 'error');
        }
    }

    // ============================================================================
    // 🌐 WEBSOCKET E TEMPO REAL
    // ============================================================================
    
    connectWebSocket() {
        return new Promise((resolve, reject) => {
            try {
                const wsURL = `ws://${window.location.host}/ws/cockpit`;
                this.wsConnection = new WebSocket(wsURL);
                
                this.wsConnection.onopen = () => {
                    console.log('🔗 WebSocket conectado');
                    this.isConnected = true;
                    resolve();
                };
                
                this.wsConnection.onmessage = (event) => {
                    const data = JSON.parse(event.data);
                    this.handleWebSocketMessage(data);
                };
                
                this.wsConnection.onerror = (error) => {
                    console.error('❌ Erro WebSocket:', error);
                    reject(error);
                };
                
                this.wsConnection.onclose = () => {
                    console.log('🔌 WebSocket desconectado');
                    this.isConnected = false;
                    setTimeout(() => this.connectWebSocket(), 5000);
                };
                
            } catch (error) {
                reject(error);
            }
        });
    }

    handleWebSocketMessage(data) {
        switch (data.type) {
            case 'agent_status_update':
                this.updateAgentStatus(data.agent_id, data.status);
                break;
            case 'new_alert':
                this.addAlert(data.alert);
                break;
            case 'metrics_update':
                this.updateMetrics(data.metrics);
                break;
            case 'system_notification':
                this.showNotification(data.message, data.level);
                break;
        }
    }

    // ============================================================================
    // 📊 DADOS E MÉTRICAS
    // ============================================================================
    
    async loadInitialData() {
        try {
            const [summary, agents, clients, financial, aiUsage, alerts] = await Promise.all([
                this.fetchDashboardSummary(),
                this.fetchAgentsStatus(),
                this.fetchClientsOverview(),
                this.fetchFinancialHealth(),
                this.fetchAIUsage(),
                this.fetchActiveAlerts()
            ]);
            
            this.updateDashboardSummary(summary);
            this.updateAgentsDisplay(agents.agents);
            this.updateClientsDisplay(clients);
            this.updateFinancialDisplay(financial);
            this.updateAIUsageDisplay(aiUsage);
            this.updateAlertsDisplay(alerts.alerts);
            
        } catch (error) {
            console.error('Erro ao carregar dados iniciais:', error);
        }
    }

    async fetchDashboardSummary() {
        const response = await fetch(`${this.baseURL}/api/cockpit/dashboard/summary`);
        return await response.json();
    }

    async fetchAgentsStatus() {
        const response = await fetch(`${this.baseURL}/api/cockpit/agents/status`);
        return await response.json();
    }

    async fetchClientsOverview() {
        const response = await fetch(`${this.baseURL}/api/cockpit/clients/overview`);
        return await response.json();
    }

    async fetchFinancialHealth() {
        const response = await fetch(`${this.baseURL}/api/cockpit/financial/health`);
        return await response.json();
    }

    async fetchAIUsage() {
        const response = await fetch(`${this.baseURL}/api/cockpit/ai/usage`);
        return await response.json();
    }

    async fetchActiveAlerts() {
        const response = await fetch(`${this.baseURL}/api/cockpit/alerts/active`);
        return await response.json();
    }

    // ============================================================================
    // 🎨 ATUALIZAÇÃO DA INTERFACE
    // ============================================================================
    
    updateDashboardSummary(data) {
        if (!data) return;
        
        const updateElement = (selector, value) => {
            const element = document.querySelector(selector);
            if (element) element.textContent = value;
        };
        
        updateElement('#total-agents', data.total_agents || 0);
        updateElement('#online-agents', data.online_agents || 0);
        updateElement('#total-clients', data.total_clients || 0);
        updateElement('#active-clients', data.active_clients || 0);
        updateElement('#total-revenue', `R$ ${(data.total_revenue || 0).toLocaleString('pt-BR')}`);
        updateElement('#ai-credits-used', (data.ai_credits_used || 0).toLocaleString());
    }

    updateAgentsDisplay(agents) {
        if (!agents) return;
        
        const agentsContainer = document.querySelector('#agents-container');
        if (!agentsContainer) return;
        
        agentsContainer.innerHTML = '';
        
        agents.forEach(agent => {
            const agentCard = document.createElement('div');
            agentCard.className = `agent-card status-${agent.status}`;
            agentCard.innerHTML = `
                <div class="agent-avatar">
                    <img src="${agent.avatar || '/static/images/penguin-default.png'}" alt="${agent.name}">
                    <div class="status-indicator status-${agent.status}"></div>
                </div>
                <div class="agent-info">
                    <h3>${agent.name}</h3>
                    <p>Status: ${agent.status}</p>
                    <p>Última atividade: ${new Date(agent.last_activity).toLocaleString('pt-BR')}</p>
                    <p>Tarefas: ${agent.task_count || 0}</p>
                </div>
            `;
            agentsContainer.appendChild(agentCard);
        });
    }

    updateClientsDisplay(data) {
        if (!data || !data.clients) return;
        
        const clientsContainer = document.querySelector('#clients-container');
        if (!clientsContainer) return;
        
        clientsContainer.innerHTML = '';
        
        data.clients.forEach(client => {
            const clientCard = document.createElement('div');
            clientCard.className = 'client-card';
            clientCard.innerHTML = `
                <div class="client-info">
                    <h3>${client.name}</h3>
                    <p>Status: <span class="status-${client.status}">${client.status}</span></p>
                    <p>Plano: ${client.plan}</p>
                    <p>Créditos: ${client.credits || 0}</p>
                    <p>Último acesso: ${new Date(client.last_access).toLocaleString('pt-BR')}</p>
                </div>
            `;
            clientsContainer.appendChild(clientCard);
        });
    }

    updateFinancialDisplay(data) {
        if (!data) return;
        
        const updateElement = (selector, value) => {
            const element = document.querySelector(selector);
            if (element) element.textContent = value;
        };
        
        updateElement('#mrr-value', `R$ ${(data.mrr || 0).toLocaleString('pt-BR')}`);
        updateElement('#churn-rate', `${(data.churn_rate || 0).toFixed(2)}%`);
        updateElement('#lifetime-value', `R$ ${(data.lifetime_value || 0).toLocaleString('pt-BR')}`);
        
        // Atualizar gráfico de receita se existir
        if (this.revenueChart && data.revenue_trend) {
            this.revenueChart.data.labels = data.revenue_trend.map(item => item.month);
            this.revenueChart.data.datasets[0].data = data.revenue_trend.map(item => item.revenue);
            this.revenueChart.update();
        }
    }

    updateAIUsageDisplay(data) {
        if (!data) return;
        
        const updateElement = (selector, value) => {
            const element = document.querySelector(selector);
            if (element) element.textContent = value;
        };
        
        updateElement('#total-ai-requests', (data.total_requests || 0).toLocaleString());
        updateElement('#ai-cost-month', `R$ ${(data.monthly_cost || 0).toLocaleString('pt-BR')}`);
        updateElement('#avg-response-time', `${(data.avg_response_time || 0).toFixed(2)}ms`);
        
        // Atualizar gráfico de uso de IA se existir
        if (this.aiUsageChart && data.usage_by_service) {
            this.aiUsageChart.data.labels = Object.keys(data.usage_by_service);
            this.aiUsageChart.data.datasets[0].data = Object.values(data.usage_by_service);
            this.aiUsageChart.update();
        }
    }

    updateAlertsDisplay(alerts) {
        if (!alerts) return;
        
        const alertsContainer = document.querySelector('#alerts-container');
        if (!alertsContainer) return;
        
        alertsContainer.innerHTML = '';
        
        alerts.forEach(alert => {
            const alertElement = document.createElement('div');
            alertElement.className = `alert alert-${alert.level}`;
            alertElement.innerHTML = `
                <div class="alert-content">
                    <span class="alert-icon">⚠️</span>
                    <span class="alert-message">${alert.message}</span>
                    <span class="alert-time">${new Date(alert.created_at).toLocaleString('pt-BR')}</span>
                </div>
                <button class="alert-close" onclick="cockpitManager.dismissAlert('${alert.id}')">×</button>
            `;
            alertsContainer.appendChild(alertElement);
        });
    }

    updateAgentStatus(agentId, status) {
        const agentCard = document.querySelector(`[data-agent-id="${agentId}"]`);
        if (agentCard) {
            agentCard.className = `agent-card status-${status}`;
            const statusIndicator = agentCard.querySelector('.status-indicator');
            if (statusIndicator) {
                statusIndicator.className = `status-indicator status-${status}`;
            }
        }
    }

    addAlert(alert) {
        const alertsContainer = document.querySelector('#alerts-container');
        if (!alertsContainer) return;
        
        const alertElement = document.createElement('div');
        alertElement.className = `alert alert-${alert.level} alert-new`;
        alertElement.innerHTML = `
            <div class="alert-content">
                <span class="alert-icon">⚠️</span>
                <span class="alert-message">${alert.message}</span>
                <span class="alert-time">${new Date().toLocaleString('pt-BR')}</span>
            </div>
            <button class="alert-close" onclick="cockpitManager.dismissAlert('${alert.id}')">×</button>
        `;
        
        alertsContainer.insertBefore(alertElement, alertsContainer.firstChild);
        
        // Remover classe de novo depois de 3 segundos
        setTimeout(() => {
            alertElement.classList.remove('alert-new');
        }, 3000);
    }

    async dismissAlert(alertId) {
        try {
            await fetch(`${this.baseURL}/api/cockpit/alerts/${alertId}/dismiss`, {
                method: 'POST'
            });
            
            const alertElement = document.querySelector(`[data-alert-id="${alertId}"]`);
            if (alertElement) {
                alertElement.remove();
            }
        } catch (error) {
            console.error('Erro ao dispensar alerta:', error);
        }
    }

    updateMetrics(metrics) {
        if (!metrics) return;
        
        const updateElement = (selector, value) => {
            const element = document.querySelector(selector);
            if (element) element.textContent = value;
        };
        
        // Atualizar métricas do sistema
        updateElement('#cpu-usage', `${metrics.cpu_usage}%`);
        updateElement('#memory-usage', `${metrics.memory_usage}%`);
        updateElement('#disk-usage', `${metrics.disk_usage}%`);
        
        // Atualizar gráficos se existirem
        if (this.cpuChart) {
            this.cpuChart.data.datasets[0].data.push(metrics.cpu_usage);
            this.cpuChart.data.labels.push(new Date().toLocaleTimeString());
            
            if (this.cpuChart.data.labels.length > 20) {
                this.cpuChart.data.labels.shift();
                this.cpuChart.data.datasets[0].data.shift();
            }
            
            this.cpuChart.update();
        }
    }

    showNotification(message, level = 'info') {
        const notification = document.createElement('div');
        notification.className = `notification notification-${level}`;
        notification.innerHTML = `
            <span class="notification-message">${message}</span>
            <button class="notification-close" onclick="this.parentElement.remove()">×</button>
        `;
        
        const container = document.querySelector('#notifications-container') || document.body;
        container.appendChild(notification);
        
        // Auto-remover após 5 segundos
        setTimeout(() => {
            if (notification.parentElement) {
                notification.remove();
            }
        }, 5000);
    }

    addChatMessage(type, message, agentName = null) {
        const chatContainer = document.querySelector('#chat-messages');
        if (!chatContainer) return;
        
        const messageElement = document.createElement('div');
        messageElement.className = `chat-message chat-${type}`;
        messageElement.innerHTML = `
            <div class="message-header">
                <span class="message-sender">${type === 'user' ? 'Você' : (agentName || 'Agente')}</span>
                <span class="message-time">${new Date().toLocaleTimeString()}</span>
            </div>
            <div class="message-content">${message}</div>
        `;
        
        chatContainer.appendChild(messageElement);
        chatContainer.scrollTop = chatContainer.scrollHeight;
    }

    // ============================================================================
    // 🤖 COMUNICAÇÃO COM AGENTES
    // ============================================================================
    
    async sendMessageToAgent(agentId, message) {
        try {
            const response = await fetch(`${this.baseURL}/api/cockpit/agents/${agentId}/chat`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ message })
            });
            
            const data = await response.json();
            
            if (data.success) {
                this.addChatMessage('user', message);
                this.addChatMessage('agent', data.response, data.agent_name);
                return data;
            } else {
                throw new Error(data.error);
            }
        } catch (error) {
            console.error('Erro ao enviar mensagem:', error);
            this.showNotification('Erro na comunicação', 'error');
        }
    }

    async assignTaskToAgent(agentId, task, priority = 'medium') {
        try {
            const response = await fetch(`${this.baseURL}/api/cockpit/orchestration/assign-task`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ agent_id: agentId, task, priority })
            });
            
            const data = await response.json();
            
            if (data.success) {
                this.showNotification(`Tarefa atribuída a ${data.agent_name}`, 'success');
                return data;
            } else {
                throw new Error(data.error);
            }
        } catch (error) {
            console.error('Erro ao atribuir tarefa:', error);
            this.showNotification('Erro ao atribuir tarefa', 'error');
        }
    }

    async orchestrateMultiAgent(agentIds, project) {
        try {
            const response = await fetch(`${this.baseURL}/api/cockpit/orchestration/multi-agent`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ agent_ids: agentIds, project })
            });
            
            const data = await response.json();
            
            if (data.success) {
                this.showNotification('Colaboração multi-agente iniciada', 'success');
                return data;
            } else {
                throw new Error(data.error);
            }
        } catch (error) {
            console.error('Erro na orquestração:', error);
            this.showNotification('Erro na orquestração', 'error');
        }
    }

    // ============================================================================
    // 📈 RELATÓRIOS
    // ============================================================================
    
    async generateReport(type, dateRange = 'last_30_days') {
        try {
            const response = await fetch(`${this.baseURL}/api/cockpit/reports/generate`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ type, date_range: dateRange })
            });
            
            const data = await response.json();
            
            if (data.success) {
                this.displayReport(data);
                this.showNotification('Relatório gerado com sucesso', 'success');
                return data;
            } else {
                throw new Error(data.error);
            }
        } catch (error) {
            console.error('Erro ao gerar relatório:', error);
            this.showNotification('Erro na geração do relatório', 'error');
        }
    }

    // ============================================================================
    // 🎨 INTERFACE E ATUALIZAÇÕES
    // ============================================================================
    
    updateAgentsDisplay(agents) {
        agents.forEach(agent => {
            const agentElement = document.querySelector(`[data-agent="${agent.name.toLowerCase()}"]`);
            if (agentElement) {
                // Atualizar status visual
                agentElement.classList.toggle('online', agent.is_online);
                agentElement.classList.toggle('offline', !agent.is_online);
                
                // Atualizar tooltip com informações
                agentElement.title = `${agent.name} - ${agent.status}\nPerformance: ${agent.performance_score}%\nTarefas: ${agent.tasks_completed}`;
            }
        });
    }

    updateMetricsDisplay(metrics) {
        // Atualizar métricas de sistema
        if (document.getElementById('cpu-usage')) {
            document.getElementById('cpu-usage').textContent = `${metrics.system.cpu_usage.toFixed(1)}%`;
        }
        
        if (document.getElementById('memory-usage')) {
            document.getElementById('memory-usage').textContent = `${metrics.system.memory_usage.toFixed(1)}%`;
        }
        
        if (document.getElementById('active-agents')) {
            document.getElementById('active-agents').textContent = metrics.business.active_agents;
        }
        
        if (document.getElementById('total-revenue')) {
            document.getElementById('total-revenue').textContent = this.formatCurrency(metrics.business.total_revenue);
        }
    }

    updateAlertsDisplay(alerts) {
        const alertsContainer = document.getElementById('alerts-container');
        if (alertsContainer) {
            alertsContainer.innerHTML = '';
            
            alerts.forEach(alert => {
                const alertElement = this.createAlertElement(alert);
                alertsContainer.appendChild(alertElement);
            });
        }
    }

    createAlertElement(alert) {
        const div = document.createElement('div');
        div.className = `alert alert-${alert.level}`;
        div.innerHTML = `
            <div class="alert-icon">${this.getAlertIcon(alert.level)}</div>
            <div class="alert-content">
                <div class="alert-message">${alert.message}</div>
                <div class="alert-time">${this.formatTime(alert.timestamp)}</div>
            </div>
        `;
        return div;
    }

    addChatMessage(type, message, agentName = null) {
        const chatContainer = document.getElementById('chat-messages');
        if (chatContainer) {
            const messageElement = document.createElement('div');
            messageElement.className = `message ${type}`;
            
            const time = new Date().toLocaleTimeString();
            const sender = type === 'agent' ? agentName || 'Agente' : 'Você';
            
            messageElement.innerHTML = `
                <div class="message-header">
                    <span class="sender">${sender}</span>
                    <span class="time">${time}</span>
                </div>
                <div class="message-content">${message}</div>
            `;
            
            chatContainer.appendChild(messageElement);
            chatContainer.scrollTop = chatContainer.scrollHeight;
        }
    }

    // ============================================================================
    // 🔄 ATUALIZAÇÕES AUTOMÁTICAS
    // ============================================================================
    
    startRealtimeUpdates() {
        this.updateInterval = setInterval(async () => {
            try {
                const metrics = await this.fetchRealtimeMetrics();
                this.updateMetricsDisplay(metrics);
                
                const agents = await this.fetchAgentsStatus();
                this.updateAgentsDisplay(agents.agents);
                
            } catch (error) {
                console.error('Erro na atualização automática:', error);
            }
        }, 5000); // Atualizar a cada 5 segundos
    }

    // ============================================================================
    // 🎯 EVENT LISTENERS
    // ============================================================================
    
    setupEventListeners() {
        // Chat form
        const chatForm = document.getElementById('chat-form');
        if (chatForm) {
            chatForm.addEventListener('submit', (e) => {
                e.preventDefault();
                const input = document.getElementById('chat-input');
                const message = input.value.trim();
                
                if (message && this.currentAgent) {
                    this.sendMessageToAgent(this.currentAgent, message);
                    input.value = '';
                }
            });
        }

        // Agent selection
        document.querySelectorAll('.agent-avatar').forEach(avatar => {
            avatar.addEventListener('click', (e) => {
                const agentName = e.currentTarget.dataset.agent;
                this.selectAgent(agentName);
            });
        });

        // Report generation buttons
        document.querySelectorAll('[data-report-type]').forEach(button => {
            button.addEventListener('click', (e) => {
                const reportType = e.target.dataset.reportType;
                this.generateReport(reportType);
            });
        });
    }

    selectAgent(agentName) {
        // Remover seleção anterior
        document.querySelectorAll('.agent-avatar').forEach(avatar => {
            avatar.classList.remove('selected');
        });
        
        // Selecionar novo agente
        const agentElement = document.querySelector(`[data-agent="${agentName}"]`);
        if (agentElement) {
            agentElement.classList.add('selected');
            this.currentAgent = this.getAgentIdByName(agentName);
            
            // Atualizar interface de chat
            const chatTitle = document.getElementById('chat-title');
            if (chatTitle) {
                chatTitle.textContent = `Chat com ${agentName}`;
            }
        }
    }

    // ============================================================================
    // 🛠️ UTILIDADES
    // ============================================================================
    
    formatCurrency(value) {
        return new Intl.NumberFormat('pt-BR', {
            style: 'currency',
            currency: 'BRL'
        }).format(value);
    }

    formatTime(timestamp) {
        return new Date(timestamp).toLocaleTimeString('pt-BR');
    }

    getAlertIcon(level) {
        const icons = {
            critical: '🚨',
            warning: '⚠️',
            info: 'ℹ️',
            success: '✅'
        };
        return icons[level] || 'ℹ️';
    }

    getAgentIdByName(name) {
        const agentMap = {
            'gabriel': 1,
            'humberto': 2,
            'luna': 3,
            'iris': 4,
            'diego': 5,
            'valen': 6
        };
        return agentMap[name.toLowerCase()] || 1;
    }

    showNotification(message, type = 'info') {
        // Criar elemento de notificação
        const notification = document.createElement('div');
        notification.className = `notification notification-${type}`;
        notification.innerHTML = `
            <div class="notification-icon">${this.getAlertIcon(type)}</div>
            <div class="notification-message">${message}</div>
            <button class="notification-close">&times;</button>
        `;
        
        // Adicionar ao container
        let container = document.getElementById('notifications-container');
        if (!container) {
            container = document.createElement('div');
            container.id = 'notifications-container';
            container.className = 'notifications-container';
            document.body.appendChild(container);
        }
        
        container.appendChild(notification);
        
        // Auto-remover após 5 segundos
        setTimeout(() => {
            notification.remove();
        }, 5000);
        
        // Botão fechar
        notification.querySelector('.notification-close').addEventListener('click', () => {
            notification.remove();
        });
    }

    displayReport(reportData) {
        // Implementar exibição de relatórios
        console.log('Relatório gerado:', reportData);
        
        // Aqui você pode implementar a lógica para exibir o relatório
        // em um modal, nova aba, ou área específica da interface
    }

    // ============================================================================
    // 🔌 CONTROLE DE CONEXÃO
    // ============================================================================
    
    disconnect() {
        if (this.updateInterval) {
            clearInterval(this.updateInterval);
        }
        
        if (this.wsConnection) {
            this.wsConnection.close();
        }
        
        console.log('🔌 JGNEXT Cockpit desconectado');
    }

    reconnect() {
        this.disconnect();
        setTimeout(() => {
            this.init();
        }, 1000);
    }
}

// ============================================================================
// 🚀 INICIALIZAÇÃO GLOBAL
// ============================================================================

// Inicializar quando o DOM estiver pronto
document.addEventListener('DOMContentLoaded', () => {
    window.jgNextCockpit = new JGNEXTCockpit();
});

// Exportar para uso global
window.JGNEXTCockpit = JGNEXTCockpit;
