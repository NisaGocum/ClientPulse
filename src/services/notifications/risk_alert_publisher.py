from datetime import datetime
from typing import Any, List, Optional

from services.notifications.base_observer import AlertObserver, RiskAlertEvent
from services.notifications.sqlite_notification_observer import SQLiteNotificationObserver


class RiskAlertPublisher:
    """Subject: Yüksek risk durumunda tekrar kontrolü yapıp observer'ları bilgilendirir."""

    def __init__(self, sqlite_observer: SQLiteNotificationObserver):
        self._sqlite_observer = sqlite_observer
        self._observers: List[AlertObserver] = [sqlite_observer]

    def attach(self, observer: AlertObserver) -> None:
        if observer not in self._observers:
            self._observers.append(observer)

    def detach(self, observer: AlertObserver) -> None:
        if observer in self._observers:
            self._observers.remove(observer)

    def evaluate_and_notify(
        self,
        decorated_profile: Any,
        actions: Optional[List[Any]] = None,
    ) -> bool:
        if not bool(getattr(decorated_profile, "is_high_risk", False)):
            return False

        user_id = str(decorated_profile.user_id)
        sorted_codes = tuple(sorted(getattr(decorated_profile, "reason_codes", []) or []))
        codes_key = ",".join(sorted_codes)

        # Aynı kullanıcı ve aynı etken kodları için okunmamış bildirim varsa tekrar tetikleme
        if self._sqlite_observer.has_unread_duplicate(user_id, codes_key):
            return False

        primary_team = actions[0].target_team if actions else "Customer Success"
        primary_title = actions[0].title if actions else "High churn risk detected"
        codes_display = ", ".join(sorted_codes) if sorted_codes else "GENERAL_RISK"

        event = RiskAlertEvent(
            user_id=user_id,
            risk_score=float(decorated_profile.risk_score),
            risk_level=str(decorated_profile.risk_level),
            reason_codes=sorted_codes,
            target_team=primary_team,
            message=(
                f"[{user_id}] High risk ({decorated_profile.risk_score:.2f}) — "
                f"Reasons: {codes_display}. Action: {primary_title}"
            ),
            created_at=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        )

        for observer in self._observers:
            observer.on_alert(event)

        return True