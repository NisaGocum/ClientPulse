from typing import Any, Dict, Optional

from services.strategies.base_strategy import ActionRecommendation, ActionStrategy


class LowSatisfactionStrategy(ActionStrategy):
    """Düşük memnuniyet / NPS skoru (LOW_SATISFACTION) için müdahale stratejisi."""

    def can_handle(self, reason_code: str, profile: Any) -> bool:
        return reason_code == "LOW_SATISFACTION"

    def recommend(
        self,
        profile: Any,
        factor_info: Optional[Dict[str, Any]] = None,
    ) -> ActionRecommendation:
        evidence = factor_info.get("evidence_text") if factor_info else None
        evidence_detail = f" ({evidence})" if evidence else ""

        return ActionRecommendation(
            code="LOW_SATISFACTION",
            title="Run Targeted Satisfaction Follow-Up",
            description=(
                f"Customer {profile.user_id} reflects low satisfaction{evidence_detail}. "
                "Conduct a structured feedback check-in and address specific friction points."
            ),
            target_team="Customer Success",
            priority="High",
        )