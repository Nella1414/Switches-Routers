from datetime import datetime
from pathlib import Path
from ..domain.ports import RouterReportGeneratorPort
from ..domain.entities import RouterMetrics


class HTMLReportGenerator(RouterReportGeneratorPort):
    def __init__(self, reports_dir: str = "reports"):
        self.reports_dir = Path(reports_dir)
        self.reports_dir.mkdir(parents=True, exist_ok=True)

    def generate(self, metrics: RouterMetrics) -> str:
        timestamp = metrics.timestamp.strftime("%Y%m%d_%H%M%S")
        safe_name = metrics.hostname.replace(" ", "_")
        file_path = self.reports_dir / f"reporte_{safe_name}_{timestamp}.html"

        html_content = f"""
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Reporte de Router: {metrics.hostname}</title>
    <style>
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: #333;
            margin: 0;
            padding: 20px;
            min-height: 100vh;
        }}
        .container {{
            max-width: 800px;
            margin: 0 auto;
            background: rgba(255, 255, 255, 0.95);
            border-radius: 15px;
            box-shadow: 0 10px 30px rgba(0, 0, 0, 0.3);
            padding: 30px;
            backdrop-filter: blur(10px);
        }}
        h1 {{
            color: #4a5568;
            text-align: center;
            margin-bottom: 10px;
            font-size: 2.5em;
        }}
        .generated {{
            text-align: center;
            color: #718096;
            margin-bottom: 30px;
            font-size: 1.1em;
        }}
        .metrics {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }}
        .metric-card {{
            background: #f7fafc;
            border-radius: 10px;
            padding: 20px;
            text-align: center;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
            transition: transform 0.2s;
        }}
        .metric-card:hover {{
            transform: translateY(-5px);
        }}
        .metric-label {{
            font-weight: bold;
            color: #2d3748;
            margin-bottom: 10px;
            font-size: 1.2em;
        }}
        .metric-value {{
            font-size: 1.8em;
            color: #3182ce;
            font-weight: 600;
        }}
        .observations {{
            background: #e6fffa;
            border-left: 5px solid #38b2ac;
            padding: 20px;
            border-radius: 5px;
        }}
        .observations h2 {{
            color: #2c7a7b;
            margin-top: 0;
        }}
    </style>
</head>
<body>
    <div class="container">
        <h1>Reporte de Router: {metrics.hostname}</h1>
        <p class="generated">Generado: {datetime.utcnow().isoformat()}Z</p>
        
        <div class="metrics">
            <div class="metric-card">
                <div class="metric-label">CPU</div>
                <div class="metric-value">{metrics.cpu_usage_percent if metrics.cpu_usage_percent is not None else "N/D"} %</div>
            </div>
            <div class="metric-card">
                <div class="metric-label">Temperatura</div>
                <div class="metric-value">{metrics.temperature_celsius if metrics.temperature_celsius is not None else "N/D"} °C</div>
            </div>
            <div class="metric-card">
                <div class="metric-label">Memoria</div>
                <div class="metric-value">{metrics.memory_usage_percent if metrics.memory_usage_percent is not None else "N/D"} %</div>
            </div>
            <div class="metric-card">
                <div class="metric-label">Uptime</div>
                <div class="metric-value">{metrics.uptime_seconds if metrics.uptime_seconds is not None else "N/D"} s</div>
            </div>
            <div class="metric-card">
                <div class="metric-label">Bandwidth In</div>
                <div class="metric-value">{metrics.bandwidth_in_bps if metrics.bandwidth_in_bps is not None else "N/D"} bps</div>
            </div>
            <div class="metric-card">
                <div class="metric-label">Bandwidth Out</div>
                <div class="metric-value">{metrics.bandwidth_out_bps if metrics.bandwidth_out_bps is not None else "N/D"} bps</div>
            </div>
        </div>
        
        <div class="observations">
            <h2>Observaciones</h2>
            <p>(Agregar reglas o comentarios aquí)</p>
        </div>
    </div>
</body>
</html>
"""

        file_path.write_text(html_content, encoding="utf-8")
        return str(file_path)
