import sys
sys.path.append("src")

from builders.customer_profile_builder import CustomerProfileBuilder


builder = CustomerProfileBuilder()

customer = (
    builder
    .set_user_id("CUST-001")
    .set_signup_date("2025-01-15")
    .set_country("TR")
    .set_company_size(25)
    .set_industry("SaaS")
    .set_plan_type("Pro")
    .set_monthly_price(150.0)
    .set_billing_period("monthly")
    .set_seats_purchased(20)
    .set_discount_pct(10.0)
    .set_payment_method("card")
    .set_total_revenue(1500.0)
    .set_ltv_12m(1800.0)
    .set_sessions_per_month(30)
    .set_feature_usage_score(85.0)
    .set_support_tickets(2)
    .set_payment_failures(0)
    .set_last_active_date("2025-11-27")
    .set_churned(False)
    .set_tenure_months(10)
    .set_acquisition_channel("organic")
    .build()
)

print("=== BUILDER TESTI ===")
print("Musteri ID:", customer.user_id)
print("Plan:", customer.plan_type)
print("Sirket buyuklugu:", customer.company_size)
print("Churn durumu:", customer.churned)
print("Churn tarihi:", customer.churn_date)
print("Nesne turu:", type(customer).__name__)