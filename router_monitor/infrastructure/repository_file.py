import json
from datetime import datetime
from pathlib import Path
from ..domain.ports import RouterMetricsRepositoryPort
from ..domain.entities import RouterMetrics


class RouterJSONFileRepository(RouterMetricsRepositoryPort):
    def __init__(self, base_path: str = 'data_routers'):
        self.base_path = Path(base_path)
        self.base_path.mkdir(parents=True, exist_ok=True)

    def save(self, metrics: RouterMetrics) -> None:
        date_str = datetime.utcnow().strftime('%Y%m%d')
        file_path = self.base_path / f'router_metrics_{date_str}.jsonl'
        with file_path.open('a', encoding='utf-8') as f:
            f.write(json.dumps(metrics.to_dict(), ensure_ascii=False) + '\n')
