from typing import Any, Dict, Optional

from services.strategies.base_strategy import ActionRecommendation, ActionStrategy


class HighPriceSensitivityStrategy(ActionStrategy):
    """Yüksek fiyat hassasiyeti (HIGH_PRICE_SENSITIVITY) için müdahale stratejisi."""

    def can_handle(self, reason_code: str, profile: Any) -> bool:
        return reason_code == "HIGH_PRICE_SENSITIVITY"

    def recommend(
        self,
        profile: Any,
        factor_info: Optional[Dict[str, Any]] = None,
    ) -> ActionRecommendation:
        evidence = factor_info.get("evidence_text") if factor_info else None
        evidence_detail = f" ({evidence})" if evidence else ""
        monthly_price = getattr(profile, "monthly_price", None)
        billing_period = getattr(profile, "billing_period", None)
        price_note = (
            f" Current price: ${float(monthly_price):.2f}"
            + (f" ({billing_period})" if billing_period else "")
            + "."
            if monthly_price is not None
            else ""
        )
        is_high_risk = bool(getattr(profile, "is_high_risk", False))

        return ActionRecommendation(
            code="HIGH_PRICE_SENSITIVITY",
            title="Review Subscription Value & Plan Options",
            description=(
                f"Customer {profile.user_id} shows price-sensitivity risk{evidence_detail}.{price_note} "
                "Demonstrate measurable ROI and review suitable tier or billing-cycle options."
            ),
            target_team="Account Management",
            priority="High" if is_high_risk else "Medium",
        )