#!/usr/bin/env python3
"""
Script para testar o funcionamento do chat
"""

import http.client
import json
import random

def test_chat_server(server, port, endpoint):
    """Testa o servidor de chat"""
    print(f"\n[INFO] Testando servidor {server}:{port}{endpoint}")
    
    agentes = ["gabriel", "luna", "diego", "humberto", "valen"]
    mensagens = [
        "Como posso integrar meu sistema com API REST?",
        "Preciso de um relatório financeiro para o próximo trimestre",
        "Quero melhorar a segurança da minha aplicação web",
        "Estou tendo problemas com o banco de dados",
        "Preciso criar uma campanha de marketing digital"
    ]
    
    # Seleciona um agente e mensagem aleatórios para o teste
    agente = random.choice(agentes)
    mensagem = random.choice(mensagens)
    
    # Monta o payload
    payload = json.dumps({
        "agent": agente,
        "message": mensagem
    })
    
    # Configura headers
    headers = {
        'Content-Type': 'application/json'
    }
    
    try:
        # Cria conexão
        conn = http.client.HTTPConnection(server, port)
        
        # Envia requisição
        print(f"[INFO] Enviando mensagem para {agente}: {mensagem}")
        conn.request("POST", endpoint, payload, headers)
        
        # Obtém resposta
        response = conn.getresponse()
        
        if response.status == 200:
            # Lê o corpo da resposta
            data = response.read().decode()
            result = json.loads(data)
            
            print(f"\n[OK] Resposta recebida com sucesso")
            print(f"  - Agente: {result.get('agent', 'desconhecido')}")
            print(f"  - Mensagem: {result.get('message', 'vazia')}")
            print(f"  - Resposta: {result.get('response', 'sem resposta')}")
            
            return True
        else:
            print(f"\n[ERRO] Falha na requisição: {response.status} {response.reason}")
            return False
            
    except Exception as e:
        print(f"\n[ERRO] Exceção durante o teste: {e}")
        return False
    finally:
        if 'conn' in locals():
            conn.close()

def main():
    """Função principal"""
    print("\n=== TESTE DE FUNCIONALIDADE DO CHAT ===")
    
    # Testa o servidor de chat na porta 5001
    servidor_5001 = test_chat_server("localhost", 5001, "/api/chat")
    
    # Testa o servidor principal na porta 5000
    servidor_5000 = test_chat_server("localhost", 5000, "/api/cockpit/chat")
    
    # Resume os resultados
    print("\n=== RESULTADO DOS TESTES ===")
    print(f"Servidor de chat (porta 5001): {'OK' if servidor_5001 else 'FALHA'}")
    print(f"Servidor principal (porta 5000): {'OK' if servidor_5000 else 'FALHA'}")
    
    # Fornece instruções com base nos resultados
    print("\n=== CONCLUSÃO ===")
    if servidor_5001 or servidor_5000:
        print("[OK] O sistema de chat está funcionando corretamente em pelo menos um servidor.")
        if servidor_5001:
            print("     - O servidor de chat dedicado (porta 5001) está respondendo.")
        if servidor_5000:
            print("     - O servidor principal (porta 5000) está respondendo.")
    else:
        print("[FALHA] Nenhum servidor de chat está funcionando.")
        print("\n=== INSTRUÇÕES PARA RESOLUÇÃO ===")
        print("1. Inicie o servidor de chat: python chat_server_simple.py (porta 5001)")
        print("2. Verifique se o servidor principal está em execução: python dashboard_server.py (porta 5000)")
        print("3. Tente novamente este teste após iniciar os servidores")

if __name__ == "__main__":
    main()
