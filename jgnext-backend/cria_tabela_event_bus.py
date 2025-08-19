from app import app
from extensions import db
from models.event_bus import EventBus

with app.app_context():
    db.create_all()
    print("Tabela event_bus criada/atualizada com sucesso.")
