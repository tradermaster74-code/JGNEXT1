import os
import openai
import anthropic

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
CLAUDE_API_KEY = os.getenv("CLAUDE_API_KEY")

def ask_openai_agent(prompt, agent_name="Agente JGNEXT"):
    if not OPENAI_API_KEY:
        return "OPENAI_API_KEY não configurada."
    client = openai.OpenAI(api_key=OPENAI_API_KEY)
    try:
        response = client.chat.completions.create(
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
        return f"Erro ao consultar OpenAI: {str(e)}"

def ask_claude_agent(prompt, agent_name="Agente JGNEXT"):
    if not CLAUDE_API_KEY:
        return "CLAUDE_API_KEY não configurada."
    try:
        client = anthropic.Anthropic(api_key=CLAUDE_API_KEY)
        response = client.messages.create(
            model="claude-3-haiku-20240307",
            max_tokens=256,
            temperature=0.7,
            system=f"Você é o agente {agent_name} do JGNEXT.",
            messages=[{"role": "user", "content": prompt}]
        )
        return response.content[0].text.strip()
    except Exception as e:
        return f"Erro ao consultar Claude: {str(e)}"