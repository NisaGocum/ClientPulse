from typing import Any, Dict, Optional

from services.strategies.base_strategy import ActionRecommendation, ActionStrategy


class HighSupportTicketsStrategy(ActionStrategy):
    """Yoğun veya çözülemeyen destek talepleri (HIGH_SUPPORT_TICKETS) için müdahale stratejisi."""

    def can_handle(self, reason_code: str, profile: Any) -> bool:
        return reason_code == "HIGH_SUPPORT_TICKETS"

    def recommend(
        self,
        profile: Any,
        factor_info: Optional[Dict[str, Any]] = None,
    ) -> ActionRecommendation:
        evidence = factor_info.get("evidence_text") if factor_info else None
        evidence_detail = f" ({evidence})" if evidence else ""

        return ActionRecommendation(
            code="HIGH_SUPPORT_TICKETS",
            title="Escalate & Resolve Support Bottlenecks",
            description=(
                f"Customer {profile.user_id} has elevated support ticket volume{evidence_detail}. "
                "Prioritize unresolved tickets, coordinate root-cause resolution, and confirm closure."
            ),
            target_team="Support",
            priority="High",
        )