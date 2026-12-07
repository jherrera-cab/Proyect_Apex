from pathlib import Path
from typing import Literal, Optional
from pydantic import BaseModel, Field, field_validator, model_validator


class ParseConfig(BaseModel):
    format: str = Field(..., min_length=1, description="Formato de strftime, ej: %d/%m/%Y")


class TargetConfig(BaseModel):
    name: str = Field(..., min_length=1)
    name_table: str = Field(..., min_length=1)
    dtype: Literal["str", "int", "float", "date"]
    
    @field_validator("name_table")
    @classmethod
    def normalize_table_name(cls, value: str) -> str:
        return value.strip().lower()


class ColumnMapping(BaseModel):
    source: str = Field(..., min_length=1)
    target: TargetConfig
    parse: Optional[ParseConfig] = None
    filter: Optional[str] = None
    clone: Optional[bool] = None

    @model_validator(mode="after")
    def check_date_has_parse(self) -> "ColumnMapping":
        if self.target.dtype == "date" and self.parse is None:
            raise ValueError(
                f"La columna '{self.source}' es de tipo 'date' pero no tiene bloque 'parse'"
            )
        return self


class SheetConfig(BaseModel):
    name: str = Field(..., min_length=1)
    # Amplía el Literal si en el YAML usas "informative" además de "master" y "detail"
    role: Literal["master", "detail", "informative"]
    key_join: list[str] = Field(..., min_length=1)
    columns: list[ColumnMapping] = Field(..., min_length=1)

    @model_validator(mode="after")
    def check_unique_target(self) -> "SheetConfig":
        seen_target: set[tuple[str, str]] = set()
        duplicates: list[str] = []

        for col in self.columns:
            key = (col.target.name_table, col.target.name)
            if key in seen_target:
                duplicates.append(
                    f"tabla '{col.target.name_table}' -> columna '{col.target.name}' (origen: {col.source})"
                )
            seen_target.add(key)

        if duplicates:
            raise ValueError(
                "Se encontraron destinos duplicados en la configuracion:\n - "
                + "\n - ".join(duplicates)
            )
        return self


class SourceConfig(BaseModel):
    excel_dir: Path
    sheet_name: SheetConfig
    name_file: str = Field(..., min_length=1)


class PipelineConfig(BaseModel):
    allowed_tables: list[str] = Field(..., min_length=1)
    sources: list[SourceConfig] = Field(..., min_length=1)

    @field_validator("allowed_tables")
    @classmethod
    def normalize_allowed_tables(cls, tables: list[str]) -> list[str]:
        return [t.strip().lower() for t in tables if t.strip()]

    @model_validator(mode="after")
    def check_tables_are_allowed(self) -> "PipelineConfig":
        valid_tables = set(self.allowed_tables)
        invalid_entries: list[str] = []

        for source in self.sources:
            for col in source.sheet_name.columns:
                if col.target.name_table not in valid_tables:
                    invalid_entries.append(
                        f"archivo '{source.excel_dir.name}' -> columna '{col.source}' "
                        f"apunta a tabla '{col.target.name_table}' (no declarada en allowed_tables)"
                    )

        if invalid_entries:
            raise ValueError(
                f"Tablas destino no permitidas (válidas: {sorted(valid_tables)}):\n  - "
                + "\n  - ".join(invalid_entries)
            )
        return self