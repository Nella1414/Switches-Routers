from abc import ABC, abstractmethod
from typing import Optional
from .entities import SwitchMetrics


class MetricsProviderPort(ABC):
    """Puerto que define cómo obtener métricas de un switch."""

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


class MetricsRepositoryPort(ABC):
    """Puerto para persistir o enviar las métricas (puede ser BD, archivo, API externa)."""

    @abstractmethod
    def save(self, metrics: SwitchMetrics) -> None:
        raise NotImplementedError


class ReportGeneratorPort(ABC):
    """Puerto para generar un reporte (HTML, Markdown, PDF, etc.) a partir de métricas."""

    @abstractmethod
    def generate(self, metrics: SwitchMetrics) -> str:
        """Genera un reporte y devuelve la ruta del archivo creado."""
        raise NotImplementedError
