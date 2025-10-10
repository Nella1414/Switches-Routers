from datetime import datetime
from pathlib import Path
from ...domain.ports import ReportGeneratorPort
from ...domain.entities import SwitchMetrics


class MarkdownReportGenerator(ReportGeneratorPort):
    def __init__(self, reports_dir: str = "reports"):
        self.reports_dir = Path(reports_dir)
        self.reports_dir.mkdir(parents=True, exist_ok=True)

    def generate(self, metrics: SwitchMetrics) -> str:
        timestamp = metrics.timestamp.strftime("%Y%m%d_%H%M%S")
        safe_name = metrics.hostname.replace(" ", "_")
        file_path = self.reports_dir / f"reporte_{safe_name}_{timestamp}.md"
        lines = [
            f"# Reporte de Switch: {metrics.hostname}",
            "",
            f"Generado: {datetime.utcnow().isoformat()}Z",
            "",
            "## Métricas",
            f"- CPU: {metrics.cpu_usage_percent if metrics.cpu_usage_percent is not None else 'N/D'} %",
            f"- Temperatura: {metrics.temperature_celsius if metrics.temperature_celsius is not None else 'N/D'} °C",
            f"- Memoria: {metrics.memory_usage_percent if metrics.memory_usage_percent is not None else 'N/D'} %",
            f"- Uptime: {metrics.uptime_seconds if metrics.uptime_seconds is not None else 'N/D'} s",
            f"- Timestamp métrica: {metrics.timestamp.isoformat()}Z",
            "",
            "## Observaciones",
            "(Agregar reglas o comentarios aquí)",
        ]
        file_path.write_text("\n".join(lines), encoding="utf-8")
        return str(file_path)
