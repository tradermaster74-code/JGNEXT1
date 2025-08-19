import psycopg2
import random
import string
from sqlalchemy import create_engine

from extensions import db


def generate_password(length=16):
    chars = string.ascii_letters + string.digits
    return ''.join(random.choice(chars) for _ in range(length))

def create_tenant_db(tenant_name, pg_superuser, pg_password, pg_host='localhost', pg_port=5432):
    from sqlalchemy_utils import database_exists, create_database
    db_name = f'jgnext_{tenant_name}'
    db_user = f'user_{tenant_name}'
    db_pass = generate_password()
    # Conexão como superuser
    conn = psycopg2.connect(dbname='postgres', user=pg_superuser, password=pg_password, host=pg_host, port=pg_port)
    conn.autocommit = True
    cur = conn.cursor()
    # Cria banco
    cur.execute(f"CREATE DATABASE {db_name};")
    # Cria usuário
    cur.execute(f"CREATE USER {db_user} WITH PASSWORD '{db_pass}';")
    # Permissão
    cur.execute(f"GRANT ALL PRIVILEGES ON DATABASE {db_name} TO {db_user};")
    cur.close()
    conn.close()
    # Rodar migrações/tabelas
    db_url = f'postgresql://{db_user}:{db_pass}@{pg_host}:{pg_port}/{db_name}'
    engine = create_engine(db_url)
    if not database_exists(engine.url):
        create_database(engine.url)
    from app import create_app
    app = create_app()
    with app.app_context():
        db.create_all(bind=engine)
    print(f"Banco {db_name} e usuário {db_user} criados com sucesso!")
    return db_name, db_user, db_pass

# Exemplo de uso:
# create_tenant_db('farmynex', 'postgres', 'sua_senha_root', 'localhost', 5432)
