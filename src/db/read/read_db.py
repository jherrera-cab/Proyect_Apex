from loguru import logger

# Recibe: engine de SQLAlchemy y nombre de la tabla destino
# Ejecuta: consulta document_number, state y date_asigment
# Retorna: lista de filas (RowMapping o tuplas)

def read_table(engine, text_query, limit: int = 5):
    
    query = text_query

    with engine.connect() as conn:
        result = conn.execute(query, {"limit": limit})
        return result.mappings().all()

    logger.success(f"Lectura de la base de datos terminado exitosamente.")
