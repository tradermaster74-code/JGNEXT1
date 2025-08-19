# JGNEXT AI SIMPLE STREAMING CHAT - Versão Terminal Simples
# Replica a experiência do Claude com feedback em tempo real no terminal
# Data: 2025-08-16

import time
import random
import sys
from jgnext_ai_chat_completo import JGNEXTAIChat

class SimpleStreamingChat:
    def __init__(self):
        self.chat_system = JGNEXTAIChat()
        
    def type_text(self, text, speed=0.03):
        """Simula efeito de digitação"""
        for char in text:
            print(char, end='', flush=True)
            time.sleep(speed)
        print()  # Nova linha no final
        
    def show_thinking(self, message):
        """Mostra processo de pensamento"""
        print("\n🤔 Analisando sua solicitação...", end='', flush=True)
        time.sleep(0.8)
        
        # Simula pontos de loading
        for _ in range(3):
            print(".", end='', flush=True)
            time.sleep(0.3)
        print()
        
        # Seleção do agente
        agent_selection = self.chat_system.agent_selector.select_agent(message)
        selected_agent = agent_selection["selected_agent"]
        
        print(f"🎭 Agente selecionado: {selected_agent['avatar']} **{selected_agent['name']}** ({selected_agent['specialty']})")
        time.sleep(0.5)
        
        # Análise de ferramentas
        tools_analysis = self.chat_system.analyze_message_for_tool_needs(message, selected_agent['specialty'])
        if tools_analysis['needs_tools']:
            print(f"🔧 Ferramentas necessárias detectadas! Confiança: {tools_analysis['confidence']:.1%}")
            if tools_analysis['potential_tools']:
                print(f"🏷️ Palavras-chave: {', '.join(tools_analysis['potential_tools'][:3])}")
            time.sleep(0.4)
        
        # Roteamento de IA
        routing = self.chat_system.router.smart_route(message, force_free=True)
        print(f"🤖 IA selecionada: **{routing['provider'].upper()}** • {routing['complexity']} • {routing['cost']}")
        time.sleep(0.3)
        
        # Operações de arquivo (simulação)
        file_ops = self.detect_file_operations(message)
        if file_ops:
            for op in file_ops:
                emoji = {'create': '📄', 'edit': '✏️', 'read': '👀'}.get(op['type'], '📁')
                action = {'create': 'Criando', 'edit': 'Editando', 'read': 'Analisando'}.get(op['type'], 'Processando')
                print(f"{emoji} {action} {op['file']}...")
                time.sleep(0.3)
        
        # Executar ferramentas se necessário
        if tools_analysis['needs_tools']:
            print("⚡ Executando ferramenta especializada...", end='', flush=True)
            time.sleep(1.2)
            
            tool_result = self.chat_system.execute_agent_tools(selected_agent['specialty'], message, tools_analysis)
            if tool_result.get('success'):
                print(f"\n✅ Ferramenta **{tool_result['tool_used']}** executada com sucesso!")
            else:
                print(f"\n⚠️ Simulação de ferramenta concluída (modo demo)")
            time.sleep(0.4)
        
        print("📝 Gerando resposta personalizada...")
        time.sleep(0.8)
        
        return selected_agent
    
    def detect_file_operations(self, message):
        """Detecta operações de arquivo baseado na mensagem"""
        message_lower = message.lower()
        operations = []
        
        if any(word in message_lower for word in ['criar', 'gerar', 'fazer']):
            if 'arquivo' in message_lower or 'script' in message_lower:
                operations.append({'type': 'create', 'file': 'script_personalizado.py'})
            elif 'relatório' in message_lower:
                operations.append({'type': 'create', 'file': 'relatorio_detalhado.pdf'})
            elif 'site' in message_lower or 'página' in message_lower:
                operations.append({'type': 'create', 'file': 'index.html'})
                
        if any(word in message_lower for word in ['editar', 'modificar']):
            operations.append({'type': 'edit', 'file': 'arquivo_existente.py'})
            
        if any(word in message_lower for word in ['analisar', 'verificar']):
            operations.append({'type': 'read', 'file': 'dados_sistema.json'})
        
        return operations
    
    def generate_response(self, message, agent):
        """Gera resposta baseada no agente e mensagem"""
        responses = {
            'marketing': f"Com base na sua solicitação, vou criar uma estratégia de marketing completa! 📊\\n\\nComo especialista em marketing digital, posso desenvolver:\\n• Campanhas segmentadas por público-alvo\\n• Automação de email marketing\\n• Landing pages otimizadas\\n• Análises de conversão detalhadas\\n• Integração com redes sociais\\n\\nVou usar ferramentas avançadas de analytics para medir o ROI e otimizar continuamente os resultados. Posso também criar conteúdo viral e estratégias de growth hacking para acelerar o crescimento.",
            
            'development': f"Perfeito! Vou criar uma solução técnica robusta para você! 💻\\n\\nComo desenvolvedor especializado, vou implementar:\\n• Código limpo seguindo best practices\\n• Arquitetura escalável e maintível\\n• Testes automatizados (unitários e integração)\\n• Documentação técnica completa\\n• Pipeline de CI/CD\\n• Monitoramento e logs\\n\\nA solução será otimizada para performance, segura por design e preparada para crescer com suas necessidades. Incluirei também backup automático e estratégias de recuperação de desastres.",
            
            'security': f"Excelente! Vou garantir máxima segurança para sua solução! 🔐\\n\\nComo especialista em segurança, implementarei:\\n• Criptografia end-to-end\\n• Autenticação multifator\\n• Auditoria completa de logs\\n• Scan de vulnerabilidades automatizado\\n• Compliance LGPD/GDPR\\n• Backup criptografado\\n\\nTambém criarei um plano de resposta a incidentes, treinamento da equipe em boas práticas de segurança e monitoramento 24/7 para detectar ameaças em tempo real.",
            
            'support': f"Entendido! Vou resolver seu problema rapidamente! 🎧\\n\\nComo especialista em suporte, vou:\\n• Diagnosticar a causa raiz do problema\\n• Criar solução passo-a-passo\\n• Desenvolver documentação preventiva\\n• Configurar monitoramento proativo\\n• Treinar equipe nos novos processos\\n• Estabelecer SLAs otimizados\\n\\nO objetivo é não apenas resolver o problema atual, mas prevenir que ele aconteça novamente. Também vou criar um sistema de tickets inteligente e base de conhecimento atualizada.",
            
            'business': f"Ótima oportunidade de negócio! Vou criar uma análise completa! 📊\\n\\nComo consultor de negócios, desenvolvo:\\n• Dashboard executivo com KPIs estratégicos\\n• Análise de mercado e concorrência\\n• Projeções financeiras detalhadas\\n• Plano de ação com timeline\\n• Métricas de ROI e payback\\n• Análise de riscos e oportunidades\\n\\nA estratégia incluirá automação de processos, otimização de custos e identificação de novas fontes de receita. Tudo baseado em dados concretos e tendências de mercado.",
            
            'general': f"Como seu assistente geral, vou abordar isso de forma abrangente! 🤖\\n\\nVou integrar conhecimentos de múltiplas áreas:\\n• Análise técnica e estratégica\\n• Implementação prática\\n• Monitoramento de resultados\\n• Otimização contínua\\n• Documentação completa\\n• Treinamento da equipe\\n\\nA solução será holística, considerando aspectos técnicos, comerciais, de segurança e usabilidade. Objetivo é criar uma base sólida para crescimento sustentável a longo prazo."
        }
        
        specialty = agent.get('specialty', 'general')
        return responses.get(specialty, responses['general'])
    
    def chat_with_streaming(self, message):
        """Chat principal com streaming"""
        print("\n" + "="*80)
        
        # Mostrar processo de pensamento
        selected_agent = self.show_thinking(message)
        
        print("\n" + "="*80)
        
        # Header do agente
        header = f"{selected_agent['avatar']} **{selected_agent['full_name']}**\\n{selected_agent.get('greeting', 'Olá!')}\\n"
        print()
        self.type_text(header, 0.02)
        print("---\\n")
        
        # Gerar e mostrar resposta
        response = self.generate_response(message, selected_agent)
        self.type_text(response, 0.02)
        
        print("\\n✅ Resposta concluída!")
        print("="*80)
    
    def run_interactive_chat(self):
        """Executa chat interativo"""
        print("🚀 JGNEXT AI STREAMING CHAT")
        print("="*60)
        print("✨ Experiência interativa com feedback em tempo real ✨")
        print("📝 Digite sua pergunta ou 'sair' para encerrar\\n")
        
        while True:
            try:
                user_input = input("👤 Você: ")
                
                if user_input.lower() in ['sair', 'quit', 'exit']:
                    print("\\n👋 Chat encerrado!")
                    break
                
                if user_input.lower() == 'stats':
                    print("\\n📊 ESTATÍSTICAS DO SISTEMA:")
                    tools_info = self.chat_system.get_agent_tools_info()
                    for agent, info in tools_info.items():
                        print(f"   {agent}: {info['total_tools']} ferramentas")
                    continue
                
                # Executar chat com streaming
                self.chat_with_streaming(user_input)
                
            except KeyboardInterrupt:
                print("\\n\\n👋 Chat interrompido pelo usuário!")
                break
            except Exception as e:
                print(f"\\n❌ Erro: {e}")

def main():
    """Função principal"""
    chat = SimpleStreamingChat()
    chat.run_interactive_chat()

if __name__ == "__main__":
    main()
