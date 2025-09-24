from ..domain.entities import RouterMetrics
from ..domain.ports import (
    RouterMetricsProviderPort,
    RouterMetricsRepositoryPort,
    RouterReportGeneratorPort
)


class CollectRouterMetricsUseCase:
    def __init__(self, provider: RouterMetricsProviderPort, repository: RouterMetricsRepositoryPort, report_generator: RouterReportGeneratorPort | None = None):
        self._provider = provider
        self._repository = repository
        self._report_generator = report_generator

    def execute(self, host: str, hostname: str, generate_report: bool = True) -> RouterMetrics:
        cpu = self._provider.get_cpu_usage(host)
        temp = self._provider.get_temperature(host)
        mem = self._provider.get_memory_usage(host)
        uptime = self._provider.get_uptime(host)
        bin_ = self._provider.get_bandwidth_in(host)
        bout = self._provider.get_bandwidth_out(host)
        metrics = RouterMetrics(
            hostname=hostname,
            cpu_usage_percent=cpu,
            temperature_celsius=temp,
            memory_usage_percent=mem,
            uptime_seconds=uptime,
            bandwidth_in_bps=bin_,
            bandwidth_out_bps=bout
        )
        self._repository.save(metrics)
        if generate_report and self._report_generator:
            self._report_generator.generate(metrics)
        return metrics
