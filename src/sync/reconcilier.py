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
    to_update_match: pl.DataFrame
    #to_update_missing: pl.DataFrame

rules = SyncRules(
    key_col='document_number',
    compare_cols=['state_assigment', 'date_assigment'],
    missing_updates={'state_assigment':'activo', 'date_assigment':'2026-12-09'}
)

def reconcile_dataframes(
    df_db: pl.DataFrame,
    df_incoming: pl.DataFrame,
    
) -> ReconcileResult:
    """
    Compara el estado actual en BD (df_db) contra el lote entrante (df_incoming)
    y separa los registros en INSERT, UPDATE por cambio y UPDATE por ausencia.
    """
    
    k = rules.key_col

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
    retired_data = [
        pl.lit(valor).cast(data_current.schema[col].alias(col))
        for col, valor in rules.missing_updates.items()
    ]
    
    retired = (
        data_current.join(new_data, on=k, how="anti")
        .select([k])
        .with_columns(retired_data)
    )


    return ReconcileResult(
        new_data,
        retired
        )