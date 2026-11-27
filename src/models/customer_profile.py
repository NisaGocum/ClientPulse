
from dataclasses import dataclass
from datetime import date
from typing import Optional


@dataclass
class CustomerProfile:
    # Kimlik ve şirket bilgileri
    user_id: str
    signup_date: date
    country: str
    company_size: int
    industry: str

    # Abonelik bilgileri
    plan_type: str
    monthly_price: float
    billing_period: str
    seats_purchased: int
    discount_pct: float
    payment_method: str

    # Gelir bilgileri
    total_revenue: float
    ltv_12m: float

    # Kullanım bilgileri
    sessions_per_month: int
    feature_usage_score: float
    support_tickets: int
    payment_failures: int
    last_active_date: date

    # Müşteri durumu
    churned: bool
    churn_date: Optional[date]
    tenure_months: int

    # Edinim bilgisi
    acquisition_channel: str
