from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Tuple


@dataclass
class RiskAlertEvent:
    """Yüksek risk tespit edildiğinde yayınlanan bildirim olayı."""

    user_id: str
    risk_score: float
    risk_level: str
    reason_codes: Tuple[str, ...]
    target_team: str
    message: str
    created_at: str


class AlertObserver(ABC):
    """Bildirim olaylarını dinleyen gözlemcilerin arayüzü (Observer)."""

    @abstractmethod
    def on_alert(self, event: RiskAlertEvent) -> None:
        raise NotImplementedError