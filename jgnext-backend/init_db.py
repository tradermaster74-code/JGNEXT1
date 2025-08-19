"""
Script para inicializar o banco SQLite e criar todas as tabelas do projeto JGNEXT.
"""
from src.models.db import Base, engine
from src.models import user
from src.models import activity
# Adicione outros modelos conforme necessário

def main():
    print("Inicializando banco de dados...")
    Base.metadata.create_all(bind=engine)
    print("Banco de dados inicializado com sucesso!")

if __name__ == "__main__":
    main()
