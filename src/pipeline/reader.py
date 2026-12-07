import polars as pl
from loguru import logger
from pathlib import Path
from config.config_models import SourceConfig, ColumnMapping, PipelineConfig
from src.pipeline.transform import split_lazy_frame_by_table

def read_source_lazy(cfg_reader: dict) -> pl.LazyFrame:
    sheet_name: str = cfg_reader['sheet_name']
    excel_path = cfg_reader["excel_dir"]
    column_cfg: list[dict] = cfg_reader["columns"]

    source_cols: list[str] = [c["source"] for c in column_cfg]
    
    df = pl.read_excel(
        source=excel_path,
        sheet_name=sheet_name,
        engine='calamine',
        columns=source_cols
    )
    lf = df.lazy()

    for col_cfg in column_cfg:
        except_value = col_cfg["filter"]
        if except_value is not None:
            lf = lf.filter(pl.col(col_cfg["source"]) == except_value)

    return lf 
    