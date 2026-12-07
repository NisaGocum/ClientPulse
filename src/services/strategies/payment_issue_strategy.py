from typing import Any, Dict, Optional

from services.strategies.base_strategy import ActionRecommendation, ActionStrategy


class PaymentIssueStrategy(ActionStrategy):
    """Ödeme aksaklıkları (PAYMENT_ISSUE) için müdahale stratejisi."""

    def can_handle(self, reason_code: str, profile: Any) -> bool:
        return reason_code == "PAYMENT_ISSUE"

    def recommend(
        self,
        profile: Any,
        factor_info: Optional[Dict[str, Any]] = None,
    ) -> ActionRecommendation:
        evidence = factor_info.get("evidence_text") if factor_info else None
        evidence_detail = f" ({evidence})" if evidence else ""
        payment_method = getattr(profile, "payment_method", None)
        method_note = f" Payment method: {payment_method}." if payment_method else ""

        return ActionRecommendation(
            code="PAYMENT_ISSUE",
            title="Resolve Payment Failure & Prevent Interruption",
            description=(
                f"Customer {profile.user_id} has payment failure signals{evidence_detail}.{method_note} "
                "Prompt billing update and verify renewal readiness to avoid involuntary churn."
            ),
            target_team="Billing",
            priority="High",
        )