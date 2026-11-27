from models.customer_profile import CustomerProfile


class CustomerProfileBuilder:

    def __init__(self):
        self._data = {}

    def set_user_id(self, value):
        self._data["user_id"] = value
        return self

    def set_signup_date(self, value):
        self._data["signup_date"] = value
        return self

    def set_country(self, value):
        self._data["country"] = value
        return self

    def set_company_size(self, value):
        self._data["company_size"] = value
        return self

    def set_industry(self, value):
        self._data["industry"] = value
        return self

    def set_plan_type(self, value):
        self._data["plan_type"] = value
        return self

    def set_monthly_price(self, value):
        self._data["monthly_price"] = value
        return self

    def set_billing_period(self, value):
        self._data["billing_period"] = value
        return self

    def set_seats_purchased(self, value):
        self._data["seats_purchased"] = value
        return self

    def set_discount_pct(self, value):
        self._data["discount_pct"] = value
        return self

    def set_payment_method(self, value):
        self._data["payment_method"] = value
        return self

    def set_total_revenue(self, value):
        self._data["total_revenue"] = value
        return self

    def set_ltv_12m(self, value):
        self._data["ltv_12m"] = value
        return self

    def set_sessions_per_month(self, value):
        self._data["sessions_per_month"] = value
        return self

    def set_feature_usage_score(self, value):
        self._data["feature_usage_score"] = value
        return self

    def set_support_tickets(self, value):
        self._data["support_tickets"] = value
        return self

    def set_payment_failures(self, value):
        self._data["payment_failures"] = value
        return self

    def set_last_active_date(self, value):
        self._data["last_active_date"] = value
        return self

    def set_churned(self, value):
        self._data["churned"] = value
        return self

    def set_churn_date(self, value):
        self._data["churn_date"] = value
        return self

    def set_tenure_months(self, value):
        self._data["tenure_months"] = value
        return self

    def set_acquisition_channel(self, value):
        self._data["acquisition_channel"] = value
        return self

    def build(self):
        required_fields = [
            "user_id", "signup_date", "country", "company_size",
            "industry", "plan_type", "monthly_price", "billing_period",
            "seats_purchased", "discount_pct", "payment_method",
            "total_revenue", "ltv_12m", "sessions_per_month",
            "feature_usage_score", "support_tickets", "payment_failures",
            "last_active_date", "churned", "tenure_months",
            "acquisition_channel"
        ]

        missing_fields = [
            field for field in required_fields
            if field not in self._data
        ]

        if missing_fields:
            raise ValueError(
                "Eksik CustomerProfile alanlari: "
                + ", ".join(missing_fields)
            )

        self._data.setdefault("churn_date", None)
        return CustomerProfile(**self._data)