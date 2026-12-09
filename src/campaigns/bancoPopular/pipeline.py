import polars as pl


from ...read_yaml.read_yaml import extract_key_model, load_and_validate_config
from src.pipeline.reader import read_source_lazy
from src.pipeline.transform import split_lazy_frame_by_table
from ...db.query.querys import select_client
from ...db.connection.connect_db import build_pg_engine
from ...db.read_db import read_table
from src.sync.reconcilier import reconcile_dataframes


def data_bco_popular(path_yaml:str, name_portfolio:str):
    pipeline_cfg = load_and_validate_config(path_yaml, name_portfolio)
        
    cfg_reader = extract_key_model(pipeline_cfg, 'bp_synerjoy')
    
    
    lf_lazy = read_source_lazy(cfg_reader)
    
    dict_df = split_lazy_frame_by_table(lf_lazy, cfg_reader["columns"])

    lf_client = dict_df["client"]
    df_client = lf_client.collect()
    #print(df_client)

    text_query = select_client('apex', 'client')
    engine = build_pg_engine()
    rows = read_table(engine, text_query,limit=50)  

    client = pl.DataFrame(rows)  
    
    print(f"filas recuperadas: {len(rows)}")

    

    new_data, retired = reconcile_dataframes(df_db= client, df_incoming= df_client)

    print(f"Tabla de nuevos datos:\n{new_data}")
    print(len(new_data))

    print(f"Tabla de nuevos datos:\n{retired}")
    print(len(retired))

