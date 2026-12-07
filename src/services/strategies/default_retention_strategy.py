from typing import Any, Dict, Optional

from services.strategies.base_strategy import ActionRecommendation, ActionStrategy


class DefaultRetentionStrategy(ActionStrategy):
    """Özel bir etken eşleşmediğinde veya genel risk durumunda çalışan varsayılan strateji."""

    def can_handle(self, reason_code: str, profile: Any) -> bool:
        return True

    def recommend(
        self,
        profile: Any,
        factor_info: Optional[Dict[str, Any]] = None,
    ) -> ActionRecommendation:
        fallback_codes = getattr(profile, "reason_codes", None) or []
        code = (
            factor_info.get("code")
            if factor_info and factor_info.get("code")
            else (fallback_codes[0] if fallback_codes else "GENERAL_RISK")
        )
        risk_score = float(getattr(profile, "risk_score", 0.0))
        is_high_risk = bool(getattr(profile, "is_high_risk", False))

        return ActionRecommendation(
            code=code,
            title="Execute Proactive Retention Check-In",
            description=(
                f"Customer {profile.user_id} has a churn risk score of {risk_score:.2f}. "
                "Review account activity and initiate a proactive retention outreach."
            ),
            target_team="Customer Success",
            priority="High" if is_high_risk else "Medium",
        )