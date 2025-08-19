"""
Chat routes
"""
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks, WebSocket
from typing import Dict, List, Any, Optional
from app.services.ai_chat.ai_chat_service import JGNEXTAIChat
from app.services.agent.agent_selector import AgentSpecialty

router = APIRouter(prefix="/api/chat", tags=["chat"])

# Instância global do serviço de chat
chat_service = JGNEXTAIChat()

@router.post("/message")
async def process_message(message: Dict[str, Any]):
    """
    Processa uma mensagem do usuário e retorna a resposta do agente
    """
    user_id = message.get("user_id", "anonymous")
    content = message.get("content", "")
    
    if not content:
        raise HTTPException(status_code=400, detail="Mensagem vazia")
        
    result = chat_service.process_message(user_id, content)
    return result
    
@router.get("/history/{user_id}")
async def get_history(user_id: str):
    """
    Retorna o histórico de conversa de um usuário
    """
    history = chat_service.get_conversation_history(user_id)
    return {"user_id": user_id, "history": history}

@router.websocket("/ws/{user_id}")
async def chat_websocket(websocket: WebSocket, user_id: str):
    """
    Endpoint WebSocket para chat em tempo real
    """
    await websocket.accept()
    
    try:
        # Criar conversa para o usuário se não existir
        chat_service.create_conversation(user_id)
        
        # Enviar mensagem de boas-vindas
        await websocket.send_json({
            "type": "system",
            "content": "Conectado ao serviço de chat JGNEXT."
        })
        
        # Loop de processamento de mensagens
        while True:
            # Receber mensagem do cliente
            data = await websocket.receive_json()
            
            message = data.get("content", "")
            if not message:
                await websocket.send_json({
                    "type": "error",
                    "content": "Mensagem vazia"
                })
                continue
                
            # Processar a mensagem (versão simplificada sem streaming)
            result = chat_service.process_message(user_id, message)
            
            # Enviar resposta ao cliente
            await websocket.send_json({
                "type": "message",
                "content": result["response"],
                "agent": result["agent"],
                "specialty": result["specialty"],
                "timestamp": data.get("timestamp", "")
            })
            
    except Exception as e:
        # Log do erro
        print(f"Erro no WebSocket: {str(e)}")
    finally:
        # Fechar conexão
        await websocket.close()
