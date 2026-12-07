from typing import Any, Dict, Optional
from services.strategies.base_strategy import ActionRecommendation, ActionStrategy


class LowUsageStrategy(ActionStrategy):
    def can_handle(self, reason_code: str, profile: Any) -> bool:
        return reason_code == "LOW_USAGE"

    def recommend(
        self,
        profile: Any,
        factor_info: Optional[Dict[str, Any]] = None,
    ) -> ActionRecommendation:
        evidence = factor_info.get("evidence_text") if factor_info else None
        detail = f" ({evidence})" if evidence else ""
        return ActionRecommendation(
            code="LOW_USAGE",
            title="Schedule Usage Check-in & Quick Start Guide",
            description=(
                f"User {profile.user_id} has low session activity{detail}. "
                "Send a concise getting-started guide and offer a brief usage walkthrough."
            ),
            target_team="Customer Success",
            priority="High" if bool(getattr(profile, "is_high_risk", False)) else "Medium",
        )