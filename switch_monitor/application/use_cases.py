from dataclasses import asdict
from typing import List
from ..domain.entities import SwitchMetrics
from ..domain.ports import MetricsProviderPort, MetricsRepositoryPort, ReportGeneratorPort


class CollectSwitchMetricsUseCase:
    def __init__(self, provider: MetricsProviderPort, repository: MetricsRepositoryPort, report_generator: ReportGeneratorPort | None = None):
        self._provider = provider
        self._repository = repository
        self._report_generator = report_generator

    def execute(self, host: str, hostname: str, generate_report: bool = True) -> SwitchMetrics:
        cpu = self._provider.get_cpu_usage(host)
        temp = self._provider.get_temperature(host)
        mem = self._provider.get_memory_usage(host)
        uptime = self._provider.get_uptime(host)
        metrics = SwitchMetrics(
            hostname=hostname,
            cpu_usage_percent=cpu,
            temperature_celsius=temp,
            memory_usage_percent=mem,
            uptime_seconds=uptime
        )
        self._repository.save(metrics)
        if generate_report and self._report_generator:
            self._report_generator.generate(metrics)
        return metrics
