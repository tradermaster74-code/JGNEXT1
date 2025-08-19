from extensions import db

task_tools = db.Table(
    'task_tools',
    db.Column('task_id', db.Integer, db.ForeignKey('ia_task.id')),
    db.Column('tool_id', db.Integer, db.ForeignKey('ia_tool.id'))
)

class IATask(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    description = db.Column(db.String(255))
    status = db.Column(db.String(50))
    result = db.Column(db.Text)
    created_at = db.Column(db.DateTime, server_default=db.func.now())
    updated_at = db.Column(db.DateTime, onupdate=db.func.now())
    tools = db.relationship('IATool', secondary=task_tools, backref='tasks')