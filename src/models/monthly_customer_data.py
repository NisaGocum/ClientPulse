
from dataclasses import dataclass
from datetime import date


@dataclass
class MonthlyCustomerData:
    # Kimlik ve zaman bilgileri
    user_id: str
    month: date
    tenure_month: int

    # Abonelik ve gelir bilgileri
    plan_type: str
    monthly_price: float
    mrr: float

    # Kullanım bilgileri
    sessions: int
    feature_usage_score: float
    active_seats: int

    # Destek ve ödeme bilgileri
    support_tickets: int
    payment_failures: int

    # Müşteri durumu
    churned: bool
    churned_next_month: bool

    # Diğer bilgiler
    nps_score: int
    product_incident: bool
