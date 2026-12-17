from dataclasses import dataclass
from typing import Any
import polars as pl


@dataclass(frozen=True)
class SyncRules:
    """Reglas declarativas de sincronización para cualquier cartera."""
    key_col: str
    compare_cols: list[str]
    missing_updates: dict[str, Any]


@dataclass(frozen=True)
class ReconcileResult:
    """Particiones resultantes del cruce entre BD y lote entrante."""
    to_insert: pl.DataFrame
    to_update_missing: pl.DataFrame
    to_update_match: pl.DataFrame
    
def reconcile_dataframes(
    df_db: pl.DataFrame,
    df_incoming: pl.DataFrame,
    rules: SyncRules
) -> ReconcileResult:
    """
    Compara el estado actual en BD (df_db) contra el lote entrante (df_incoming)
    y separa los registros en INSERT, UPDATE por cambio y UPDATE por ausencia.
    """
    
    k = rules.key_col

    if df_db is None or df_db.is_empty():
        new_data = df_incoming
        retired_data = None
    else:
        # Normalizar llave convirtiendo en string, limpiando caracteres y eliminando duplicados para asegurar el resultado del join
        data_new = (
            df_incoming
            .with_columns(pl.col(k).cast(pl.String).str.strip_chars())
            .unique(subset=[k], keep="last")
        )
        data_current = df_db.with_columns(pl.col(k).cast(pl.String).str.strip_chars())
    
    
        # A) Nuevos registros leidos del excel
        new_data = data_new.join(data_current, on = k, how = 'anti')
        
        # B) Filas retiradas 
        retired_data = data_current.join(data_new, on = k, how='anti')

        # C) Registro coincidentes en ambas fuentes
        persited_data = data_new.join(data_new, on=k, how='inner')

    return ReconcileResult(
        new_data,
        retired_data,
        persited_data
        )