"""
Modelo de Atividade para JGNEXT (SQLAlchemy).
"""
from sqlalchemy import Column, Integer, String, DateTime, func
from src.models.db import Base


class Activity(Base):
    __tablename__ = "activities"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    description = Column(String)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            # provide 'title' alias for API clients/tests that use 'title'
            "title": self.name,
            "description": self.description,
            "created_at": str(self.created_at),
            "updated_at": str(getattr(self, "updated_at", self.created_at)) if getattr(self, "created_at", None) is not None else None
        }
