import polars as pl
from datetime import datetime
from loguru import logger

from ...db.read.read_yaml import extract_key_model, load_and_validate_config
from ...db.read.read_excel import read_source_lazy
from src.pipeline.transform import split_lazy_frame_by_table
from ...db.query.querys import select_client
from ...db.connection.connect_db import build_pg_engine
from ...db.read.read_db import read_table
from src.sync.reconcilier import reconcile_dataframes
from src.sync.reconcilier import SyncRules, reconcile_dataframes
from src.sync.update_db import insert_new_data, update_data


def data_bco_popular(path_yaml:str, name_portfolio:str):
    pipeline_cfg = load_and_validate_config(path_yaml, name_portfolio)
        
    cfg_reader = extract_key_model(pipeline_cfg, 'bp_synerjoy')
    name_cleaning = "CEDULA"
    #Lectura archivo de excel retornando LazyFrame    
    lf_lazy = read_source_lazy(cfg_reader, name_cleaning)

    #Renombramiento de columnas y separacion de columnas por cada tabla destino
    dict_df = split_lazy_frame_by_table(lf_lazy, cfg_reader["columns"])

    lf_client = dict_df["client"]
    df_client = lf_client.collect()
    logger.info(f"Lectura con el filtro aplicado se recuperaron {len(df_client)}, filas para castigo. ")

    #Lectura de la base de datos
    text_query = select_client('apex', 'client')
    engine = build_pg_engine()
    rows = read_table(engine, text_query,limit=50)  

    rules = SyncRules(
                key_col='document_number',
                compare_cols=['state_assigment', 'date_assigment'],
                missing_updates={'state_assigment':'activo', 'date_assigment':'2026-12-09'}
            )
    
    client = pl.DataFrame(rows)  
    result = reconcile_dataframes(df_db= client, df_incoming= df_client, rules=rules)
    
    def insert_new_data_db():
        insert_new_data(df_new_data=result.to_insert, schema='apex', name_table='client')
    
    def update_data_retired():
        pk_column = 'document_number'
        list_columns_new_data = ['state_assigment', 'date_assigment', 'date_actualitation']
        df_to_sql = result.to_update_missing
        
        df_for_sql_retired = df_to_sql.with_columns(
                pl.lit(datetime.now()).alias('date_actualitation'),
                pl.lit('retired').alias('state_assigment')
            )
        
        # 2. Renombrar la llave primaria dinámicamente para el WHERE (ej: document_number -> b_document_number)
        bind_pk = f"b_{pk_column}"
        df_for_sql_retired = df_for_sql_retired.rename({pk_column: bind_pk})
        register = df_for_sql_retired.to_dicts()

        # 3. Construir explícitamente las líneas del SET a partir de la lista de columnas
        set_clauses = []
        for col in list_columns_new_data:
            # Por cada columna (ej: "state_assigment"), crea la cadena "state_assigment = :state_assigment"
            set_clauses.append(f"{col} = :{col}")
        
        # Unir todas las asignaciones separadas por coma y salto de línea
        list_set_sql_str = ",\n            ".join(set_clauses)    

        update_data(df_to_update= df_for_sql_retired, schema= 'apex',name_table='client', set_sql_str=list_set_sql_str)

    def update_data_match():
       
        pk_column = 'document_number'
        list_columns_new_data = ['state_assigment', 'date_assigment', 'date_actualitation']

        df_to_sql =  result.to_update_match
                
        df_for_sql_matched = df_to_sql.with_columns(
                pl.lit(datetime.now()).alias('date_actualitation'),
                pl.lit('active').alias('state_assigment')
            )
        
        # 2. Renombrar la llave primaria dinámicamente para el WHERE (ej: document_number -> b_document_number)
        bind_pk = f"b_{pk_column}"
        df_for_sql_matched = df_for_sql_matched.rename({pk_column: bind_pk})
        register = df_for_sql_matched.to_dicts()

        # 3. Construir explícitamente las líneas del SET a partir de la lista de columnas
        set_clauses = []
        for col in list_columns_new_data:
            # Por cada columna (ej: "state_assigment"), crea la cadena "state_assigment = :state_assigment"
            set_clauses.append(f"{col} = :{col}")
        
        # Unir todas las asignaciones separadas por coma y salto de línea
        list_set_sql_str = ",\n            ".join(set_clauses)    

        update_data(df_to_update= df_for_sql_matched, schema= 'apex',name_table='client', set_sql_str=list_set_sql_str)

    
    insert_new_data_db()
    update_data_retired()
    update_data_match()


    logger.info(f"Inicio de proceso de lectura del archivo de telefonos")
    cfg_reader_phone = extract_key_model(pipeline_cfg, 'BP_TELEFONOS_ICS_SYNERJO')
    name_cleaning_phone = "TELEPHONE_NUMBER_I"
    lf_lazy_phone = read_source_lazy(cfg_reader_phone, name_cleaning_phone)

    #Renombramiento de columnas y separacion de columnas por cada tabla destino
    dict_df_phone = split_lazy_frame_by_table(lf_lazy_phone, cfg_reader_phone["columns"])
    lf_phone = dict_df_phone["client"]
    df_phone = lf_phone.collect()