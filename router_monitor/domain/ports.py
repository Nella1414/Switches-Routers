from abc import ABC, abstractmethod
from typing import Optional
from .entities import RouterMetrics


class RouterMetricsProviderPort(ABC):
    @abstractmethod
    def get_cpu_usage(self, host: str) -> Optional[float]:
        raise NotImplementedError

    @abstractmethod
    def get_temperature(self, host: str) -> Optional[float]:
        raise NotImplementedError

    @abstractmethod
    def get_memory_usage(self, host: str) -> Optional[float]:
        raise NotImplementedError

    @abstractmethod
    def get_uptime(self, host: str) -> Optional[int]:
        raise NotImplementedError

    @abstractmethod
    def get_bandwidth_in(self, host: str) -> Optional[int]:
        raise NotImplementedError

    @abstractmethod
    def get_bandwidth_out(self, host: str) -> Optional[int]:
        raise NotImplementedError


class RouterMetricsRepositoryPort(ABC):
    @abstractmethod
    def save(self, metrics: RouterMetrics) -> None:
        raise NotImplementedError


class RouterReportGeneratorPort(ABC):
    @abstractmethod
    def generate(self, metrics: RouterMetrics) -> str:
        raise NotImplementedError
