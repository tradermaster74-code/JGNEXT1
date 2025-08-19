from extensions import db
from datetime import datetime

class NocodeMessage(db.Model):
    __tablename__ = 'nocode_messages'
    id = db.Column(db.Integer, primary_key=True)
    session_id = db.Column(db.String(64), index=True, nullable=False)
    role = db.Column(db.String(16), nullable=False)  # 'user' | 'agent' | 'system'
    kind = db.Column(db.String(16), nullable=False, default='chat')  # 'chat' | 'log' | 'status'
    agent_name = db.Column(db.String(100), nullable=True)
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)

    def to_dict(self):
        return {
            'id': self.id,
            'session_id': self.session_id,
            'role': self.role,
            'kind': self.kind,
            'agent_name': self.agent_name,
            'content': self.content,
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }
