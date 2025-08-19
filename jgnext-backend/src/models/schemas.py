"""Pydantic schemas base for /src"""
from pydantic import BaseModel

class APIModel(BaseModel):
    class Config:
        from_attributes = True
