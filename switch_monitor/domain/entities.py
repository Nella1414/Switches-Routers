from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


@dataclass
class SwitchMetrics:
    hostname: str
    cpu_usage_percent: Optional[float]
    temperature_celsius: Optional[float]
    memory_usage_percent: Optional[float]
    uptime_seconds: Optional[int]
    timestamp: datetime = field(default_factory=datetime.utcnow)

    def to_dict(self) -> dict:
        return {
            "hostname": self.hostname,
            "cpu_usage_percent": self.cpu_usage_percent,
            "temperature_celsius": self.temperature_celsius,
            "memory_usage_percent": self.memory_usage_percent,
            "uptime_seconds": self.uptime_seconds,
            "timestamp": self.timestamp.isoformat() + 'Z'
        }
