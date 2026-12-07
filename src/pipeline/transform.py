import polars as pl


def split_lazy_frame_by_table(
    base_lf: pl.LazyFrame,
    columns_cfg: list[dict],
) -> dict[str, pl.LazyFrame]:
    """Divide un LazyFrame base en un LazyFrame independiente por tabla destino y renombra sus columnas.

    Recibe:
        base_lf (pl.LazyFrame): LazyFrame de origen ya filtrado que contiene las
            columnas con sus nombres originales (``source``).
        columns_cfg (list[dict]): Lista de diccionarios con la configuración de cada
            columna. Cada elemento debe incluir al menos:
            - ``"table"`` (str): Nombre de la tabla destino (ej. ``"client"``, ``"account"``).
            - ``"source"`` (str): Nombre original de la columna en ``base_lf`` (ej. ``"CEDULA"``).
            - ``"alias"`` (str): Nombre final que tomará la columna en esa tabla (ej. ``"document_number"``).
            - ``"clone"`` (bool | None): Si es ``True``, replica la columna en las demás tablas.

    Operacion:
        1. Registra por cada tabla destino sus columnas originales (``cols_by_table``)
           y su mapa de renombrado (``rename_by_table``).
        2. Si existe una columna con ``clone == True``, la agrega al resto de tablas
           distintas a su tabla de origen.
        3. Genera un ``pl.LazyFrame`` por tabla seleccionando y renombrando sus columnas.

    Retorna:
        dict[str, pl.LazyFrame]: Diccionario con un ``pl.LazyFrame`` por tabla destino.
    """
    cols_by_table: dict[str, list[str]] = {}
    rename_by_table: dict[str, dict[str, str]] = {}

    clone_col: dict | None = next(
        (c for c in columns_cfg if c.get("clone") is True),
        None,
    )

    # Fase 1: Registrar columnas propias y alias por tabla destino
    for col_cfg in columns_cfg:
        table_name: str = col_cfg["table"]
        src_col: str = col_cfg["source"]
        alias_col: str = col_cfg["alias"]

        if table_name not in cols_by_table:
            cols_by_table[table_name] = []
            rename_by_table[table_name] = {}

        if src_col not in cols_by_table[table_name]:
            cols_by_table[table_name].append(src_col)

        rename_by_table[table_name][src_col] = alias_col

    # Fase 2: Replicar columna clonada en las demás tablas registradas
    if clone_col is not None:
        clone_src: str = clone_col["source"]
        clone_alias: str = clone_col["alias"]
        clone_origin_table: str = clone_col["table"]

        for target_table in cols_by_table:
            if target_table == clone_origin_table:
                continue

            if clone_src not in cols_by_table[target_table]:
                cols_by_table[target_table].append(clone_src)

            rename_by_table[target_table][clone_src] = clone_alias

    # Fase 3: Construir un LazyFrame por tabla
    lf_by_table: dict[str, pl.LazyFrame] = {}

    for table_name, src_cols in cols_by_table.items():
        lf_data = base_lf.select(src_cols)
        lf_data = lf_data.rename(rename_by_table[table_name])
        lf_by_table[table_name] = lf_data

    return lf_by_table