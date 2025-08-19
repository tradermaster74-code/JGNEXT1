from extensions import db

class IATool(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    description = db.Column(db.String(255))
    endpoint = db.Column(db.String(255))
    enabled = db.Column(db.Boolean, default=True)