import polars as pl
from loguru import logger
from pathlib import Path

from config.config_models import SourceConfig, ColumnMapping, PipelineConfig
from src.pipeline.transform import split_lazy_frame_by_table

def read_source_lazy(cfg_reader: dict, name_cleaning:str) -> pl.LazyFrame:
    sheet_name: str = cfg_reader['sheet_name']
    excel_path = cfg_reader["excel_dir"]
    column_cfg: list[dict] = cfg_reader["columns"]
    logger.info(f"Proceso de lectura archivo excel: {excel_path}")
    
    source_cols: list[str] = [c["source"] for c in column_cfg]
    
    df = pl.read_excel(
        source=excel_path,
        sheet_name=sheet_name,
        engine='calamine',
        columns=source_cols
    )
    logger.success(f"Lectura del archivo excel finalizado con exito, filas recuperadas {len(df)}")

    lf = df.lazy()

    # 1. Aplicar los filtros PRIMERO (limpiando espacios si es texto)
    for col_cfg in column_cfg:
        except_value = col_cfg["filter"]
        if except_value is not None:
            col_name = col_cfg["source"]
            if isinstance(except_value, str):
                lf = lf.filter(
                    pl.col(col_name).cast(pl.Utf8).str.strip_chars() == except_value.strip()
                )
            else:
                lf = lf.filter(pl.col(col_name) == except_value)

    # 2. Eliminar duplicados DESPUÉS de filtrar
    
    lf = (
        lf.with_columns(
            pl.col(name_cleaning).cast(pl.Utf8).str.strip_chars()
        )
        .unique(
            subset=name_cleaning,
            keep="first",
            maintain_order=True
        )
    )

    logger.success("Filtro y deduplicación aplicados exitosamente")
    return lf