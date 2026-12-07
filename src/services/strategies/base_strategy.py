from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any, Dict, Optional


@dataclass
class ActionRecommendation:
    code: str
    title: str
    description: str
    target_team: str
    priority: str


class ActionStrategy(ABC):
    @abstractmethod
    def can_handle(self, reason_code: str, profile: Any) -> bool:
        raise NotImplementedError

    @abstractmethod
    def recommend(
        self,
        profile: Any,
        factor_info: Optional[Dict[str, Any]] = None,
    ) -> ActionRecommendation:
        raise NotImplementedError