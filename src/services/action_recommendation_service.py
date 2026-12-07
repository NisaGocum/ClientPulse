from typing import Any, Dict, List, Optional

from services.strategies.base_strategy import ActionRecommendation, ActionStrategy
from services.strategies.default_retention_strategy import DefaultRetentionStrategy
from services.strategies.early_tenure_risk_strategy import EarlyTenureRiskStrategy
from services.strategies.high_price_sensitivity_strategy import HighPriceSensitivityStrategy
from services.strategies.high_support_tickets_strategy import HighSupportTicketsStrategy
from services.strategies.low_feature_adoption_strategy import LowFeatureAdoptionStrategy
from services.strategies.low_satisfaction_strategy import LowSatisfactionStrategy
from services.strategies.low_seat_utilization_strategy import LowSeatUtilizationStrategy
from services.strategies.low_usage_strategy import LowUsageStrategy
from services.strategies.payment_issue_strategy import PaymentIssueStrategy


class ActionRecommendationService:
    def __init__(self, strategies: Optional[List[ActionStrategy]] = None):
        self._strategies: List[ActionStrategy] = (
            strategies
            if strategies is not None
            else [
                LowUsageStrategy(),
                LowFeatureAdoptionStrategy(),
                LowSeatUtilizationStrategy(),
                HighSupportTicketsStrategy(),
                LowSatisfactionStrategy(),
                PaymentIssueStrategy(),
                HighPriceSensitivityStrategy(),
                EarlyTenureRiskStrategy(),
            ]
        )
        self._fallback = DefaultRetentionStrategy()

    def get_recommendations(self, decorated_profile: Any) -> List[ActionRecommendation]:
        reason_codes: List[str] = getattr(decorated_profile, "reason_codes", []) or []
        top_factors: List[Dict[str, Any]] = getattr(decorated_profile, "top_factors", []) or []
        factor_map = {
            factor["code"]: factor
            for factor in top_factors
            if isinstance(factor, dict) and factor.get("code")
        }

        recommendations: List[ActionRecommendation] = []
        seen_codes = set()

        for code in reason_codes:
            factor_info = factor_map.get(code)
            selected_strategy: Optional[ActionStrategy] = None

            for strategy in self._strategies:
                if strategy.can_handle(code, decorated_profile):
                    selected_strategy = strategy
                    break

            rec = (
                selected_strategy.recommend(decorated_profile, factor_info)
                if selected_strategy is not None
                else self._fallback.recommend(decorated_profile, factor_info)
            )

            if rec.code not in seen_codes:
                recommendations.append(rec)
                seen_codes.add(rec.code)

        if not recommendations and bool(getattr(decorated_profile, "is_high_risk", False)):
            default_rec = self._fallback.recommend(decorated_profile, None)
            if default_rec.code not in seen_codes:
                recommendations.append(default_rec)

        return recommendations