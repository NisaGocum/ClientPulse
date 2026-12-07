from typing import Any, Dict, Optional

from services.strategies.base_strategy import ActionRecommendation, ActionStrategy


class LowSeatUtilizationStrategy(ActionStrategy):
    """Düşük koltuk kullanımı (LOW_SEAT_UTILIZATION) risk etkeni için müdahale stratejisi."""

    def can_handle(self, reason_code: str, profile: Any) -> bool:
        return reason_code == "LOW_SEAT_UTILIZATION"

    def recommend(
        self,
        profile: Any,
        factor_info: Optional[Dict[str, Any]] = None,
    ) -> ActionRecommendation:
        evidence = factor_info.get("evidence_text") if factor_info else None
        evidence_detail = f" ({evidence})" if evidence else ""
        purchased_seats = getattr(profile, "seats_purchased", None)
        seat_note = f" Purchased seats: {purchased_seats}." if purchased_seats is not None else ""
        is_high_risk = bool(getattr(profile, "is_high_risk", False))

        return ActionRecommendation(
            code="LOW_SEAT_UTILIZATION",
            title="Optimize Team Seat Utilization",
            description=(
                f"Customer {profile.user_id} shows underutilized seats{evidence_detail}.{seat_note} "
                "Help onboard remaining team members or align seat allocation before renewal."
            ),
            target_team="Customer Success",
            priority="High" if is_high_risk else "Medium",
        )