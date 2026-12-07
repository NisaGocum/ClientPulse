from typing import Any, Dict, Optional

from services.strategies.base_strategy import ActionRecommendation, ActionStrategy


class EarlyTenureRiskStrategy(ActionStrategy):
    """Erken abonelik dönemi riski (EARLY_TENURE_RISK) için müdahale stratejisi."""

    def can_handle(self, reason_code: str, profile: Any) -> bool:
        return reason_code == "EARLY_TENURE_RISK"

    def recommend(
        self,
        profile: Any,
        factor_info: Optional[Dict[str, Any]] = None,
    ) -> ActionRecommendation:
        evidence = factor_info.get("evidence_text") if factor_info else None
        evidence_detail = f" ({evidence})" if evidence else ""
        is_high_risk = bool(getattr(profile, "is_high_risk", False))

        return ActionRecommendation(
            code="EARLY_TENURE_RISK",
            title="Reinforce Early Onboarding & Time-to-Value",
            description=(
                f"Customer {profile.user_id} is in an early subscription phase{evidence_detail}. "
                "Verify initial setup completion and help achieve early core value."
            ),
            target_team="Customer Success",
            priority="High" if is_high_risk else "Medium",
        )