import polars as pl
from loguru import logger
from datetime import datetime
from sqlalchemy import text, bindparam

from src.db.connection.connect_db import build_pg_engine


engine = build_pg_engine()

def insert_new_data(df_new_data: pl.DataFrame, schema:str, name_table:str): 
    logger.info(f"Inicio proceso INSERT en la base de datos, tabla: {name_table}")
    logger.info(f"Se van a insertar un total de: {len(df_new_data)}, registros")
    print(df_new_data.head(5))
    name_table_schema = f"{schema}.{name_table}"
    df_insert = df_new_data.with_columns(
        pl.lit('active').alias('state_assigment')
    )

    df_insert.write_database(
        table_name= name_table_schema,
        connection= engine,
        if_table_exists="append",
        engine="sqlalchemy"
    )

    logger.success(f"Insercion completada exitosamente")

def update_data(df_to_update: pl.DataFrame, schema:str, name_table:str, set_sql_str:list[str]):
    logger.info(f"Inicio proceso UPDATE en la base de datos, tabla: {name_table}")
    print(df_to_update)
    print(f"registros a afectar {len(df_to_update)}")
    register = df_to_update.to_dicts()

    sentences_update = text(f"""
        UPDATE {schema}.{name_table}
        SET 
            {set_sql_str}
        WHERE document_number = :b_document_number
        """
        )

    with engine.begin() as conn:
        result = conn.execute(sentences_update, register)
        logger.success(f"UPDATE completado. Filas afectadas: {result.rowcount}")
