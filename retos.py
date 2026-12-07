
import polars as pl

dtype_map: dict[str, pl.DataType] =  {
    "str": pl.String,
    "int": pl.Int64,
    "float": pl.Float64,
}

raw_inventory: dict[str, list[str]] = {
    "COD_ITEM": ["  X-01 ", "X-02", " X-03  "],
    "STOCK": ["25", "   ", "10"],                  # El "   " debe terminar como null (Int64)
    "COSTO": ["12.50", "8.99", ""],                # El "" debe terminar como null (Float64)
    "ULT_INGRESO": ["2026-11-01", "", "2026-11-15"], # El "" debe terminar como null (Date)
    "USUARIO_TEMP": ["admin", "admin", "admin"],   # Debe desaparecer en el resultado
}


inventory_config: list[dict[str, str | None]] = [
    {"source": "COD_ITEM", "target": "item_code", "dtype": "str", "format": None},
    {"source": "STOCK", "target": "stock_qty", "dtype": "int", "format": None},
    {"source": "COSTO", "target": "unit_cost", "dtype": "float", "format": None},
    {"source": "ULT_INGRESO", "target": "last_entry_date", "dtype": "date", "format": "%Y-%m-%d"},
]

expressions: list[pl.Expr] = []

for col in inventory_config:
    source = str(col["source"])
    target = str(col["target"])
    dtype = str(col["dtype"])

    if dtype == 'date':
        date_fmt = str(col["format"])
        expr = expr.str.to_date(format=date_fmt, strict=True)
    else:
        expr = expr.cast(dtype_map[dtype], strict=True)

    expressions.append(expr.alias(target))

clean_df: pl.DataFrame = raw_inventory.selec