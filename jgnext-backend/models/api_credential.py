from extensions import db
from datetime import datetime

class APICredential(db.Model):
    __tablename__ = 'api_credentials'
    id = db.Column(db.Integer, primary_key=True)
    service = db.Column(db.String(50), nullable=False)  # Ex: 'google_ads', 'facebook', 'twilio', 'bitly'
    label = db.Column(db.String(100), nullable=True)    # Nome amigável ou conta
    api_key = db.Column(db.String(512), nullable=False)
    extra = db.Column(db.Text, nullable=True)           # JSON para dados extras (ex: client_id, secret, etc)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'service': self.service,
            'label': self.label,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }
