import sys
from datetime import date
from pathlib import Path
import unittest

# Python'un src klasorundeki modulleri bulabilmesi icin yolu ekliyoruz
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from models.customer_profile import CustomerProfile
from models.monthly_customer_data import MonthlyCustomerData
from services.risk_prediction_service import RiskPredictionService
from decorators.risk_profile_decorator import RiskProfileDecorator


class TestRiskPredictionModule(unittest.TestCase):
    """
    3. Kisi (Tahmin, Risk Aciklama ve Etiketleme) modulu icin dogrulama testleri.
    Teslim olcutlerini otomatik olarak kontrol eder.
    """

    @classmethod
    def setUpClass(cls):
        # Singleton servisinin tek ornegini baslatir
        cls.service = RiskPredictionService()

    def test_singleton_pattern(self):
        """RiskPredictionService sinifinin Singleton desenine uydugunu dogrular."""
        service_a = RiskPredictionService()
        service_b = RiskPredictionService()
        self.assertIs(service_a, service_b)

    def test_high_risk_customer_prediction_and_explanation(self):
        """
        Yuksek riskli bir musteride:
        1) Risk skorunun esik degerini (>= 0.70) astigini,
        2) Risk seviyesinin 'High' dondugunu,
        3) Aciklama ve dayanak degerlerinin uretildigini dogrular.
        """
        high_risk_monthly = MonthlyCustomerData(
            user_id="TEST_HIGH_001",
            month="2026-11",
            plan_type="Pro",
            monthly_price=199.0,
            mrr=199.0,
            sessions=1,                 # Cok dusuk kullanim
            feature_usage_score=12.0,   # Dusuk ozellik kullanimi
            support_tickets=6,          # Yuksek destek talebi
            payment_failures=3,         # Odeme sorunu
            nps_score=2,                # Dusuk memnuniyet
            active_seats=1,
            tenure_month=2,
            product_incident=1,
            churned=0,
            churned_next_month=1
        )

        result = self.service.predict_for_user(
            user_id="TEST_HIGH_001",
            monthly_data=high_risk_monthly
        )

        self.assertGreaterEqual(result["risk_score"], result["threshold"])
        self.assertEqual(result["risk_level"], "High")
        self.assertTrue(result["is_high_risk"])
        self.assertEqual(len(result["top_factors"]), 3)
        self.assertIn("PAYMENT_ISSUE", result["reason_codes"])

    def test_low_risk_customer_prediction(self):
        """Dusuk riskli ve saglikli bir musterinin 'Low' olarak siniflandirildigini dogrular."""
        low_risk_monthly = MonthlyCustomerData(
            user_id="TEST_LOW_001",
            month="2026-11",
            plan_type="Enterprise",
            monthly_price=49.0,
            mrr=49.0,
            sessions=45,
            feature_usage_score=92.0,
            support_tickets=0,
            payment_failures=0,
            nps_score=9,
            active_seats=10,
            tenure_month=24,
            product_incident=0,
            churned=0,
            churned_next_month=0
        )

        result = self.service.predict_for_user(
            user_id="TEST_LOW_001",
            monthly_data=low_risk_monthly
        )

        self.assertLess(result["risk_score"], result["threshold"])
        self.assertEqual(result["risk_level"], "Low")
        self.assertFalse(result["is_high_risk"])

    def test_decorator_enrichment_for_person4(self):
        """
        Decorator deseninin CustomerProfile nesnesini bozmadan sardigini ve
        4. kisinin aksiyon modulu icin gerekli reason_codes ile etiketleri urettigini dogrular.
        """
        base_profile = CustomerProfile(
            user_id="TEST_DEC_001",
            signup_date=date(2026, 1, 15),
            country="Turkey",
            company_size=25,
            industry="SaaS",
            plan_type="Pro",
            monthly_price=99.0,
            billing_period="monthly",
            seats_purchased=5,
            discount_pct=0.0,
            payment_method="credit_card",
            total_revenue=990.0,
            ltv_12m=1188.0,
            sessions_per_month=2,
            feature_usage_score=20.0,
            support_tickets=5,
            payment_failures=2,
            last_active_date=date(2026, 11, 20),
            churned=False,
            churn_date=None,
            tenure_months=10,
            acquisition_channel="organic"
        )

        prediction = self.service.predict_for_user("TEST_DEC_001", profile=base_profile)
        decorated = RiskProfileDecorator(base_profile, prediction)

        # Orijinal CustomerProfile alanlarina erisim korunmali
        self.assertEqual(decorated.country, "Turkey")
        self.assertEqual(decorated.plan_type, "Pro")

        # Yeni eklenen risk etiketleri ve Kisi 4 kodlari mevcut olmali
        self.assertIsInstance(decorated.risk_labels, list)
        self.assertGreater(len(decorated.risk_labels), 0)
        self.assertIsInstance(decorated.reason_codes, list)
        self.assertTrue(all(code.isupper() for code in decorated.reason_codes))

    def test_dashboard_and_detail_consistency(self):
        """
        RiskDashboard (toplu tahmin) ile Musteri Detay (tekil tahmin) ekranlarinin
        ayni musteri icin birebir ayni skor ve duzeyi urettigini dogrular.
        """
        dashboard_df = self.service.predict_all_active_dashboard()
        sample_row = dashboard_df.iloc[0]
        sample_user_id = sample_row["user_id"]

        single_result = self.service.predict_for_user(sample_user_id)

        self.assertAlmostEqual(
            round(float(sample_row["risk_score"]), 4),
            single_result["risk_score"],
            places=4
        )
        self.assertEqual(sample_row["risk_level"], single_result["risk_level"])


if __name__ == "__main__":
    unittest.main(verbosity=2)