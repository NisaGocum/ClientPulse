import sqlite3
from types import SimpleNamespace
import unittest

from services.action_recommendation_service import ActionRecommendationService
from services.notifications.risk_alert_publisher import RiskAlertPublisher
from services.notifications.sqlite_notification_observer import SQLiteNotificationObserver


class TestActionsAndNotifications(unittest.TestCase):
    def setUp(self) -> None:
        self.db = SimpleNamespace(connection=sqlite3.connect(":memory:"))
        self.recommendation_service = ActionRecommendationService()
        self.observer = SQLiteNotificationObserver(self.db)
        self.publisher = RiskAlertPublisher(self.observer)

    def tearDown(self) -> None:
        self.db.connection.close()

    def test_recommendations_match_reason_codes(self) -> None:
        profile = SimpleNamespace(
            user_id="USR_101",
            plan_type="Pro",
            monthly_price=49.0,
            billing_period="monthly",
            payment_method="card",
            seats_purchased=5,
            risk_score=0.84,
            is_high_risk=True,
            reason_codes=["LOW_USAGE", "PAYMENT_ISSUE"],
            top_factors=[
                {"code": "LOW_USAGE", "evidence_text": "2 sessions in last 30 days"},
                {"code": "PAYMENT_ISSUE", "evidence_text": "2 failed payments"},
            ],
        )

        actions = self.recommendation_service.get_recommendations(profile)
        codes = [a.code for a in actions]

        self.assertIn("LOW_USAGE", codes)
        self.assertIn("PAYMENT_ISSUE", codes)

    def test_duplicate_unread_notification_is_suppressed_until_read(self) -> None:
        profile = SimpleNamespace(
            user_id="USR_202",
            risk_score=0.88,
            risk_level="High",
            is_high_risk=True,
            reason_codes=["LOW_USAGE", "PAYMENT_ISSUE"],
        )
        actions = self.recommendation_service.get_recommendations(profile)

        first_created = self.publisher.evaluate_and_notify(profile, actions)
        second_created = self.publisher.evaluate_and_notify(profile, actions)

        self.assertTrue(first_created)
        self.assertFalse(second_created)
        self.assertEqual(self.observer.get_unread_count(), 1)

        notifications = self.observer.get_notifications()
        notif_id = notifications[0]["id"]
        self.observer.mark_as_read(notif_id)

        self.assertEqual(self.observer.get_unread_count(), 0)

        third_created = self.publisher.evaluate_and_notify(profile, actions)
        self.assertTrue(third_created)
        self.assertEqual(self.observer.get_unread_count(), 1)

    def test_mark_all_as_read_and_clear_read(self) -> None:
        p1 = SimpleNamespace(
            user_id="USR_301",
            risk_score=0.80,
            risk_level="High",
            is_high_risk=True,
            reason_codes=["LOW_USAGE"],
        )
        p2 = SimpleNamespace(
            user_id="USR_302",
            risk_score=0.91,
            risk_level="High",
            is_high_risk=True,
            reason_codes=["PAYMENT_ISSUE"],
        )

        self.publisher.evaluate_and_notify(p1, [])
        self.publisher.evaluate_and_notify(p2, [])
        self.assertEqual(self.observer.get_unread_count(), 2)

        self.observer.mark_all_as_read()
        self.assertEqual(self.observer.get_unread_count(), 0)
        self.assertEqual(len(self.observer.get_notifications()), 2)

        self.observer.clear_read()
        self.assertEqual(len(self.observer.get_notifications()), 0)


if __name__ == "__main__":
    unittest.main()