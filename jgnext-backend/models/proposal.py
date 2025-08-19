from extensions import db
from datetime import datetime

class Proposal(db.Model):
    __tablename__ = 'proposals'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    agent_id = db.Column(db.Integer, db.ForeignKey('ai_agents.id'), nullable=True)
    requirements = db.Column(db.Text, nullable=False)  # JSON com requisitos
    integrations = db.Column(db.Text, default='[]')    # JSON lista de integrações
    estimated_price = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(32), default='pending')  # pending, approved, paid, delivered
    stripe_session_id = db.Column(db.String(128))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class Installation(db.Model):
    __tablename__ = 'installations'
    id = db.Column(db.Integer, primary_key=True)
    proposal_id = db.Column(db.Integer, db.ForeignKey('proposals.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    agent_id = db.Column(db.Integer, db.ForeignKey('ai_agents.id'), nullable=True)
    install_link = db.Column(db.String(255))
    status = db.Column(db.String(32), default='pending')  # pending, in_progress, completed, failed
    devices = db.Column(db.Integer, default=1)  # Quantidade de equipamentos
    installed_at = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
