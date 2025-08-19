import os
import openai

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY").replace('"', '')

def ask_agent(prompt, agent_name="Luna Salles"):
    """Simula uma resposta de agente de IA usando OpenAI"""
    if not OPENAI_API_KEY:
        return "IA não configurada."
    openai.api_key = OPENAI_API_KEY
    try:
        response = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": f"Você é o agente {agent_name} do JGNEXT."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=256,
            temperature=0.7
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        return f"Erro ao consultar IA: {str(e)}"