from datetime import datetime
from pathlib import Path
from ...domain.ports import ReportGeneratorPort
from ...domain.entities import SwitchMetrics


class HTMLReportGenerator(ReportGeneratorPort):
    def __init__(self, reports_dir: str = "reports"):
        self.reports_dir = Path(reports_dir)
        self.reports_dir.mkdir(parents=True, exist_ok=True)

    def generate(self, metrics: SwitchMetrics) -> str:
        timestamp = metrics.timestamp.strftime("%Y%m%d_%H%M%S")
        safe_name = metrics.hostname.replace(" ", "_")
        file_path = self.reports_dir / f"reporte_{safe_name}_{timestamp}.html"

        html_content = f"""
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Reporte de Monitoreo de Switch - {metrics.hostname}</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        
        body {{
            font-family: 'Arial', 'Helvetica', sans-serif;
            background-color: #f5f5f5;
            color: #333333;
            line-height: 1.6;
            padding: 40px 20px;
        }}
        
        .container {{
            max-width: 900px;
            margin: 0 auto;
            background-color: #ffffff;
            border: 1px solid #d0d0d0;
            box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
        }}
        
        .header {{
            background-color: #2c3e50;
            color: #ffffff;
            padding: 30px;
            border-bottom: 3px solid #34495e;
        }}
        
        .header h1 {{
            font-size: 24px;
            font-weight: 600;
            margin-bottom: 8px;
            letter-spacing: 0.5px;
        }}
        
        .header .subtitle {{
            font-size: 14px;
            color: #bdc3c7;
            font-weight: 400;
        }}
        
        .info-section {{
            padding: 25px 30px;
            background-color: #fafafa;
            border-bottom: 1px solid #e0e0e0;
        }}
        
        .info-row {{
            display: flex;
            justify-content: space-between;
            margin-bottom: 8px;
            font-size: 14px;
        }}
        
        .info-label {{
            color: #666666;
            font-weight: 500;
        }}
        
        .info-value {{
            color: #333333;
            font-weight: 400;
        }}
        
        .content {{
            padding: 30px;
        }}
        
        .section-title {{
            font-size: 18px;
            font-weight: 600;
            color: #2c3e50;
            margin-bottom: 20px;
            padding-bottom: 10px;
            border-bottom: 2px solid #34495e;
        }}
        
        .metrics-table {{
            width: 100%;
            border-collapse: collapse;
            margin-bottom: 30px;
        }}
        
        .metrics-table th {{
            background-color: #34495e;
            color: #ffffff;
            padding: 12px;
            text-align: left;
            font-size: 14px;
            font-weight: 600;
            border: 1px solid #2c3e50;
        }}
        
        .metrics-table td {{
            padding: 12px;
            border: 1px solid #d0d0d0;
            font-size: 14px;
            background-color: #ffffff;
        }}
        
        .metrics-table tr:nth-child(even) td {{
            background-color: #f9f9f9;
        }}
        
        .metric-name {{
            color: #333333;
            font-weight: 500;
        }}
        
        .metric-value {{
            color: #2c3e50;
            font-weight: 600;
            text-align: right;
        }}
        
        .observations {{
            background-color: #f8f9fa;
            border: 1px solid #d0d0d0;
            padding: 20px;
            margin-top: 20px;
        }}
        
        .observations h2 {{
            font-size: 16px;
            font-weight: 600;
            color: #2c3e50;
            margin-bottom: 12px;
        }}
        
        .observations p {{
            color: #666666;
            font-size: 14px;
            line-height: 1.6;
        }}
        
        .footer {{
            padding: 20px 30px;
            background-color: #fafafa;
            border-top: 1px solid #e0e0e0;
            text-align: center;
            font-size: 12px;
            color: #999999;
        }}
        
        @media print {{
            body {{
                background-color: #ffffff;
                padding: 0;
            }}
            .container {{
                border: none;
                box-shadow: none;
            }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>REPORTE DE MONITOREO DE SWITCH</h1>
            <div class="subtitle">Dispositivo: {metrics.hostname}</div>
        </div>
        
        <div class="info-section">
            <div class="info-row">
                <span class="info-label">Fecha de generación:</span>
                <span class="info-value">{datetime.utcnow().strftime("%d/%m/%Y %H:%M:%S")} UTC</span>
            </div>
            <div class="info-row">
                <span class="info-label">Hostname:</span>
                <span class="info-value">{metrics.hostname}</span>
            </div>
            <div class="info-row">
                <span class="info-label">Timestamp:</span>
                <span class="info-value">{metrics.timestamp.isoformat()}</span>
            </div>
        </div>
        
        <div class="content">
            <h2 class="section-title">Métricas de Rendimiento</h2>
            
            <table class="metrics-table">
                <thead>
                    <tr>
                        <th>Métrica</th>
                        <th style="text-align: right;">Valor</th>
                    </tr>
                </thead>
                <tbody>
                    <tr>
                        <td class="metric-name">Uso de CPU</td>
                        <td class="metric-value">{metrics.cpu_usage_percent if metrics.cpu_usage_percent is not None else "N/D"} %</td>
                    </tr>
                    <tr>
                        <td class="metric-name">Temperatura</td>
                        <td class="metric-value">{metrics.temperature_celsius if metrics.temperature_celsius is not None else "N/D"} °C</td>
                    </tr>
                    <tr>
                        <td class="metric-name">Uso de Memoria</td>
                        <td class="metric-value">{metrics.memory_usage_percent if metrics.memory_usage_percent is not None else "N/D"} %</td>
                    </tr>
                    <tr>
                        <td class="metric-name">Tiempo de Actividad (Uptime)</td>
                        <td class="metric-value">{metrics.uptime_seconds if metrics.uptime_seconds is not None else "N/D"} segundos</td>
                    </tr>
                </tbody>
            </table>
            
            <div class="observations">
                <h2>Observaciones</h2>
                <p>Este reporte presenta las métricas recopiladas del switch en el momento indicado. Para análisis adicionales o configuración de alertas, consulte la documentación del sistema de monitoreo.</p>
            </div>
        </div>
        
        <div class="footer">
            <p>Sistema de Monitoreo de Red | Documento generado automáticamente</p>
        </div>
    </div>
</body>
</html>
"""

        file_path.write_text(html_content, encoding="utf-8")
        return str(file_path)
