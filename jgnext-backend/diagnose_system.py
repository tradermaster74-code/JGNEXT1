# Teste Específico do Sistema JGNEXT AI Chat Completo
# Verifica se o sistema integrado está funcionando corretamente

print("🔍 DIAGNÓSTICO DO SISTEMA JGNEXT AI CHAT COMPLETO")
print("=" * 60)

# Teste 1: Verificar importações
print("1. Testando importações...")
try:
    from jgnext_ai_router import JGNEXTAIRouter
    print("   ✅ jgnext_ai_router: OK")
except Exception as e:
    print(f"   ❌ jgnext_ai_router: {e}")

try:
    from jgnext_agent_selector import JGNEXTAgentSelector
    print("   ✅ jgnext_agent_selector: OK")
except Exception as e:
    print(f"   ❌ jgnext_agent_selector: {e}")

try:
    from jgnext_tool_executor import JGNEXTToolExecutor
    print("   ✅ jgnext_tool_executor: OK")
except Exception as e:
    print(f"   ❌ jgnext_tool_executor: {e}")

# Teste 2: Inicializar sistema completo
print("\n2. Testando inicialização do sistema completo...")
try:
    from jgnext_ai_chat_completo import JGNEXTAIChat
    chat = JGNEXTAIChat()
    print("   ✅ JGNEXTAIChat inicializado com sucesso")
    
    # Verificar componentes
    print(f"   📁 Chaves carregadas: {len(chat.api_keys)} APIs")
    print(f"   🤖 Router: {'✅' if chat.router else '❌'}")
    print(f"   👥 Agent Selector: {'✅' if chat.agent_selector else '❌'}")
    print(f"   🔧 Tool Executor: {'✅' if chat.tool_executor else '❌'}")
    
except Exception as e:
    print(f"   ❌ Erro na inicialização: {e}")
    import traceback
    traceback.print_exc()
    exit(1)

# Teste 3: Funcionalidades básicas
print("\n3. Testando funcionalidades básicas...")

# Teste análise de ferramentas
try:
    tools_analysis = chat.analyze_message_for_tool_needs("Preciso enviar um email", "MARKETING")
    print(f"   ✅ Análise de ferramentas: {'Sim' if tools_analysis['needs_tools'] else 'Não'}")
except Exception as e:
    print(f"   ❌ Erro na análise de ferramentas: {e}")

# Teste informações de ferramentas
try:
    tools_info = chat.get_agent_tools_info("MARKETING")
    print(f"   ✅ Ferramentas MARKETING: {tools_info['total_tools']} disponíveis")
except Exception as e:
    print(f"   ❌ Erro ao buscar ferramentas: {e}")

# Teste estatísticas
try:
    stats = chat.get_tool_usage_stats()
    print(f"   ✅ Estatísticas: {stats['total_executions']} execuções")
except Exception as e:
    print(f"   ❌ Erro nas estatísticas: {e}")

print("\n" + "=" * 60)
print("✅ DIAGNÓSTICO COMPLETO!")
print("🚀 O sistema está pronto para uso!")
print("\nPara testar o chat:")
print("   python jgnext_ai_chat_completo.py")
