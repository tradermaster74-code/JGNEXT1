from app import app
from models.agent import AIAgent
from extensions import db

with app.app_context():
    # Atualizar Gabriel Silva
    gabriel = AIAgent.query.filter_by(name="Gabriel Silva").first()
    if gabriel:
        gabriel.set_config_params({
            "email": "gabriel.silva@jgnext.com",
            "smtp_host": "smtp.hostinger.com",
            "smtp_port": 465,
            "smtp_user": "gabriel.silva@jgnext.com",
            "smtp_password": "Lolipe00*"
        })
        db.session.commit()
        print("Configuração de Gabriel Silva atualizada.")
    else:
        print("Gabriel Silva não encontrado.")

    # Criar ou atualizar agente de suporte remoto
    suporte = AIAgent.query.filter_by(name="JGNEXT Suporte Remoto").first()
    if not suporte:
        suporte = AIAgent(
            name="JGNEXT Suporte Remoto",
            type="suporte_externo",
            status="ativo"
        )
        db.session.add(suporte)
        db.session.commit()
    suporte.set_config_params({
        "email": "contato@jgnext.com",
        "smtp_host": "smtp.hostinger.com",
        "smtp_port": 465,
        "smtp_user": "contato@jgnext.com",
        "smtp_password": "Lolipe00*"
    })
    db.session.commit()
    print("Configuração do agente de suporte remoto atualizada.")
