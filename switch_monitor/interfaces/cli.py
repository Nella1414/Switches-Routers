import argparse
import json
from ..infrastructure.metric_providers.snmp_adapter import SNMPMetricsProvider
from ..infrastructure.repositories.repository_file import JSONFileRepository
from ..infrastructure.reporters.report_markdown import MarkdownReportGenerator
from ..application.use_cases import CollectSwitchMetricsUseCase


def build_parser():
    parser = argparse.ArgumentParser(
        description="Recolectar métricas de un switch vía SNMP"
    )
    parser.add_argument("--host", required=True, help="IP o hostname del switch")
    parser.add_argument("--name", required=True, help="Nombre lógico del switch")
    parser.add_argument("--community", default="public", help="Comunidad SNMP v2c")
    parser.add_argument("--port", type=int, default=161, help="Puerto SNMP")
    parser.add_argument(
        "--output-dir", default="data", help="Directorio de salida para métricas"
    )
    parser.add_argument(
        "--no-report", action="store_true", help="No generar reporte Markdown"
    )
    parser.add_argument(
        "--reports-dir", default="reports", help="Directorio donde guardar reportes"
    )
    parser.add_argument(
        "--debug", action="store_true", help="Mostrar errores SNMP en stderr"
    )
    return parser


def main():
    parser = build_parser()
    args = parser.parse_args()

    provider = SNMPMetricsProvider(
        community=args.community, port=args.port, debug=args.debug
    )
    repo = JSONFileRepository(base_path=args.output_dir)
    report_gen = (
        None
        if args.no_report
        else MarkdownReportGenerator(reports_dir=args.reports_dir)
    )
    use_case = CollectSwitchMetricsUseCase(provider, repo, report_generator=report_gen)

    metrics = use_case.execute(
        host=args.host, hostname=args.name, generate_report=not args.no_report
    )
    print(json.dumps(metrics.to_dict(), ensure_ascii=False, indent=2))  # type: ignore


if __name__ == "__main__":
    main()
