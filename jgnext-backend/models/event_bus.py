from extensions import db
from datetime import datetime

class EventBus(db.Model):
    __tablename__ = 'event_bus'
    id = db.Column(db.Integer, primary_key=True)
    event_type = db.Column(db.String(100), nullable=False)
    payload = db.Column(db.Text, nullable=False)
    source_agent = db.Column(db.String(100), nullable=False)
    target_agent = db.Column(db.String(100), nullable=True)
    status = db.Column(db.String(20), default='pending')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    processed_at = db.Column(db.DateTime, nullable=True)

    def to_dict(self):
        return {
            'id': self.id,
            'event_type': self.event_type,
            'payload': self.payload,
            'source_agent': self.source_agent,
            'target_agent': self.target_agent,
            'status': self.status,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'processed_at': self.processed_at.isoformat() if self.processed_at else None
        }
