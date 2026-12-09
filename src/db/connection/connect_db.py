import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

# Recibe: nada (lee variables desde el archivo .env)
# Ejecuta: carga el .env, arma la URL de conexión y crea el Engine de SQLAlchemy
# Retorna: instancia de Engine lista para abrir conexiones
def build_pg_engine():
    load_dotenv()

    host = os.getenv("PGHOST", "localhost")
    port = os.getenv("PGPORT", "5432")
    dbname = os.getenv("PGDATABASE", "")
    user = os.getenv("PGUSER", "")
    password = os.getenv("PGPASSWORD", "")

    database_url = f"postgresql+psycopg://{user}:{password}@{host}:{port}/{dbname}"
    return create_engine(database_url, future=True)





