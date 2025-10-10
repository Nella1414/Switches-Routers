import json
from datetime import datetime
from pathlib import Path
from ...domain.ports import MetricsRepositoryPort
from ...domain.entities import SwitchMetrics


class JSONFileRepository(MetricsRepositoryPort):
    def __init__(self, base_path: str = "data"):
        self.base_path = Path(base_path)
        self.base_path.mkdir(parents=True, exist_ok=True)

    def save(self, metrics: SwitchMetrics) -> None:
        date_str = datetime.utcnow().strftime("%Y%m%d")
        file_path = self.base_path / f"metrics_{date_str}.jsonl"
        with file_path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(metrics.to_dict(), ensure_ascii=False) + "\n")
