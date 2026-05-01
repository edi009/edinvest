import os
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class Settings:
    data_dir: Path = field(
        default_factory=lambda: Path(os.environ.get("EDINVEST_DATA_DIR", "./data"))
    )
    timezone: str = "America/Sao_Paulo"
    cotacoes_ttl_minutes: int = 15


settings = Settings()
