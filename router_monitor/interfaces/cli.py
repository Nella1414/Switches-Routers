import argparse
import json
from ..infrastructure.snmp_adapter import RouterSNMPMetricsProvider
from ..infrastructure.repository_file import RouterJSONFileRepository
from ..infrastructure.report_markdown import RouterMarkdownReportGenerator
from ..application.use_cases import CollectRouterMetricsUseCase


def build_parser():
    parser = argparse.ArgumentParser(description='Recolectar métricas de un router vía SNMP')
    parser.add_argument('--host', required=True, help='IP o hostname del router')
    parser.add_argument('--name', required=True, help='Nombre lógico del router')
    parser.add_argument('--community', default='public', help='Comunidad SNMP v2c')
    parser.add_argument('--port', type=int, default=161, help='Puerto SNMP')
    parser.add_argument('--output-dir', default='data_routers', help='Directorio de salida')
    parser.add_argument('--reports-dir', default='router_reports', help='Directorio de reportes')
    parser.add_argument('--no-report', action='store_true', help='No generar reporte')
    return parser


def main():
    parser = build_parser()
    args = parser.parse_args()

    provider = RouterSNMPMetricsProvider(community=args.community, port=args.port)
    repo = RouterJSONFileRepository(base_path=args.output_dir)
    report_gen = None if args.no_report else RouterMarkdownReportGenerator(reports_dir=args.reports_dir)
    use_case = CollectRouterMetricsUseCase(provider, repo, report_generator=report_gen)

    metrics = use_case.execute(host=args.host, hostname=args.name, generate_report=not args.no_report)
    print(json.dumps(metrics.to_dict(), ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
