from src.pipeline.logging_setup import setup_logging
from loguru import logger
from pathlib import Path
from dataclasses import dataclass

from src.campaigns.bancoPopular.pipeline import data_bco_popular


if __name__ == "__main__":
    setup_logging()
    path_yaml = Path("config/Popular_Castigo.yaml")

    data_bco_popular(path_yaml, "popular_castigo")

    
    

