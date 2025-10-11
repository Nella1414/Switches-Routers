import argparse
import json
import sys
from ..infrastructure.metric_providers.snmp_adapter import SNMPMetricsProvider
from ..infrastructure.repositories.repository_file import JSONFileRepository
from ..infrastructure.reporters.report_markdown import MarkdownReportGenerator
from ..infrastructure.reporters.report_html import HTMLReportGenerator
from ..infrastructure.reporters.report_txt import TxtReportGenerator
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


def interactive_mode():
    print("Modo interactivo - Configura los parámetros:")

    host = input("Host (IP o hostname): ").strip()
    if not host:
        print("Host es requerido.")
        return

    name = input("Nombre del switch: ").strip()
    if not name:
        print("Nombre es requerido.")
        return

    community = input("Comunidad SNMP [public]: ").strip() or "public"

    port_str = input("Puerto SNMP [161]: ").strip()
    port = int(port_str) if port_str else 161

    output_dir = input("Directorio de salida [data]: ").strip() or "data"

    reports_dir = input("Directorio de reportes [reports]: ").strip() or "reports"

    debug = input("Modo debug (y/n) [n]: ").strip().lower() == "y"

    reporter_type = (
        input("Tipo de reporte (none/markdown/html/txt) [markdown]: ").strip().lower()
        or "markdown"
    )

    if reporter_type == "none":
        report_gen = None
    elif reporter_type == "markdown":
        report_gen = MarkdownReportGenerator(reports_dir=reports_dir)
    elif reporter_type == "html":
        report_gen = HTMLReportGenerator(reports_dir=reports_dir)
    elif reporter_type == "txt":
        report_gen = TxtReportGenerator(reports_dir=reports_dir)
    else:
        print("Tipo de reporte inválido, usando markdown")
        report_gen = MarkdownReportGenerator(reports_dir=reports_dir)

    repo_type = input("Tipo de repositorio (json) [json]: ").strip().lower() or "json"

    if repo_type == "json":
        repo = JSONFileRepository(base_path=output_dir)
    else:
        print("Tipo de repositorio inválido, usando json")
        repo = JSONFileRepository(base_path=output_dir)

    provider_type = (
        input("Proveedor de métricas (snmp) [snmp]: ").strip().lower() or "snmp"
    )

    if provider_type == "snmp":
        provider = SNMPMetricsProvider(community=community, port=port, debug=debug)
    else:
        print("Tipo de proveedor inválido, usando snmp")
        provider = SNMPMetricsProvider(community=community, port=port, debug=debug)

    use_case = CollectSwitchMetricsUseCase(provider, repo, report_generator=report_gen)

    metrics = use_case.execute(
        host=host, hostname=name, generate_report=report_gen is not None
    )
    print(json.dumps(metrics.to_dict(), ensure_ascii=False, indent=2))


def main():
    if len(sys.argv) == 1:
        interactive_mode()
    else:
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
        use_case = CollectSwitchMetricsUseCase(
            provider, repo, report_generator=report_gen
        )

        metrics = use_case.execute(
            host=args.host, hostname=args.name, generate_report=not args.no_report
        )
        print(json.dumps(metrics.to_dict(), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
