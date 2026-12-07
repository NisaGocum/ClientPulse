from typing import Any, Dict, Optional

from services.strategies.base_strategy import ActionRecommendation, ActionStrategy


class LowFeatureAdoptionStrategy(ActionStrategy):
    """Düşük özellik benimseme (LOW_FEATURE_ADOPTION) risk etkeni için müdahale stratejisi."""

    def can_handle(self, reason_code: str, profile: Any) -> bool:
        return reason_code == "LOW_FEATURE_ADOPTION"

    def recommend(
        self,
        profile: Any,
        factor_info: Optional[Dict[str, Any]] = None,
    ) -> ActionRecommendation:
        evidence = factor_info.get("evidence_text") if factor_info else None
        evidence_detail = f" ({evidence})" if evidence else ""
        plan_type = getattr(profile, "plan_type", "current plan")
        is_high_risk = bool(getattr(profile, "is_high_risk", False))

        return ActionRecommendation(
            code="LOW_FEATURE_ADOPTION",
            title="Boost Core Feature Adoption",
            description=(
                f"Customer {profile.user_id} ({plan_type}) has low feature adoption{evidence_detail}. "
                "Share practical use cases and guide the user through high-value product workflows."
            ),
            target_team="Customer Success",
            priority="High" if is_high_risk else "Medium",
        )