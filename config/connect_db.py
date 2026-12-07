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


# Recibe: engine de SQLAlchemy y nombre de la tabla destino
# Ejecuta: consulta document_number, state y date_asigment
# Retorna: lista de filas (RowMapping o tuplas)

def read_table(engine, text_query, limit: int = 5):
    
    query = text_query

    with engine.connect() as conn:
        result = conn.execute(query, {"limit": limit})
        return result.fetchall()



