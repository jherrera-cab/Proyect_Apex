from loguru import logger
from pathlib import Path
import yaml

from config.config_models import PipelineConfig, SourceConfig

def load_and_validate_config(yaml_path: Path, campaign_key: str) -> PipelineConfig:
    """
        Recibir path y hacer lectura de archivo .yaml   

        args
            yaml_path: Direccion logica de archivo
            campaign_key: Nombre del archivo o ejecucion

        return:
            
    """
    logger.info(f"Leyendo archivo de configurarion: {yaml_path}")

    with open(yaml_path, "r", encoding="utf-8") as file:
        raw_data = yaml.safe_load(file)
        

    if not isinstance(raw_data, dict) or campaign_key not in raw_data:
        raise KeyError(
            f"No se encontro la clave raiz '{campaign_key}' en el archivo Yaml"
        )

    config = PipelineConfig(**raw_data[campaign_key])

    logger.success(
        f"Configuracion '{campaign_key} validada correctamente. "
        f"Total columnas mapeadas: {len(config.sources)}"
    )
    return config

def extract_key_model(model_cfg, name_file_reader:str) -> dict:
    
    source = model_cfg.sources
    fuente_synerjoy = next(
    (src for src in source if src.name_file == name_file_reader),
    None,
    )
   
    cfg_column = []
    for col in fuente_synerjoy.sheet_name.columns:
        
        if col.filter is not None:
            filter = col.filter
            
        name = col.source
        alias = col.target.name
        table = col.target.name_table
        filter = col.filter
        
        col_map = {name, alias, table}
        cfg_column.append({
            "source": col.source,
            "alias": col.target.name,
            "table": col.target.name_table,
            "filter": col.filter,
            "clone": col.clone
        })

    return {
            'excel_dir' : fuente_synerjoy.excel_dir,
            'sheet_name' : fuente_synerjoy.sheet_name.name,
            'columns' : cfg_column
            }
