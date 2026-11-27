
import pandas as pd

from datetime import date
from models.customer_profile import CustomerProfile
from models.monthly_customer_data import MonthlyCustomerData
from validation.data_validator import DataValidator
from builders.customer_profile_builder import CustomerProfileBuilder


def convert_to_date(value):
    """Verilen değeri Python date nesnesine dönüştürür."""
    if pd.isna(value):
        return None

    return pd.to_datetime(value).date()


def load_customer_profiles(file_path):
    """Parquet dosyasındaki müşterileri CustomerProfile nesnelerine dönüştürür."""

    df = pd.read_parquet(file_path)

    required_fields = [field for field in df.columns if field != "churn_date"]

    errors = DataValidator.validate_required_fields(df, required_fields)
    errors += DataValidator.validate_unique_users(df)

    user_rules = [
        ("company_size", 1, None),
        ("seats_purchased", 1, None),
        ("discount_pct", 0, 60),
        ("feature_usage_score", 0, 100)
    ]

    errors += DataValidator.validate_numeric_ranges(df, user_rules)
    errors += DataValidator.validate_binary_fields(df, ["churned"])
    errors += DataValidator.validate_churn_consistency(df)

    if errors:
        raise ValueError("Customer verisi dogrulanamadi: " + "; ".join(errors))

    customers = []

    for _, row in df.iterrows():
        customer = (
            CustomerProfileBuilder()
            .set_user_id(row["user_id"])
            .set_signup_date(convert_to_date(row["signup_date"]))
            .set_country(str(row["country"]))
            .set_company_size(int(row["company_size"]))
            .set_industry(str(row["industry"]))
            .set_plan_type(str(row["plan_type"]))
            .set_monthly_price(float(row["monthly_price"]))
            .set_billing_period(str(row["billing_period"]))
            .set_seats_purchased(int(row["seats_purchased"]))
            .set_discount_pct(float(row["discount_pct"]))
            .set_payment_method(str(row["payment_method"]))
            .set_total_revenue(float(row["total_revenue"]))
            .set_ltv_12m(float(row["ltv_12m"]))
            .set_sessions_per_month(int(row["sessions_per_month"]))
            .set_feature_usage_score(float(row["feature_usage_score"]))
            .set_support_tickets(int(row["support_tickets"]))
            .set_payment_failures(int(row["payment_failures"]))
            .set_last_active_date(convert_to_date(row["last_active_date"]))
            .set_churned(bool(row["churned"]))
            .set_churn_date(convert_to_date(row["churn_date"]))
            .set_tenure_months(int(row["tenure_months"]))
            .set_acquisition_channel(str(row["acquisition_channel"]))
            .build()
        )

        customers.append(customer)

    return customers


def load_monthly_data(file_path):
    """Parquet dosyasındaki aylık kayıtları MonthlyCustomerData nesnelerine dönüştürür."""

    df = pd.read_parquet(file_path)

    errors = DataValidator.validate_required_fields(df, list(df.columns))
    errors += DataValidator.validate_unique_monthly_records(df)

    monthly_rules = [
        ("feature_usage_score", 0, 100),
        ("nps_score", 0, 10),
        ("monthly_price", 0, None),
        ("mrr", 0, None),
        ("sessions", 0, None),
        ("support_tickets", 0, None),
        ("payment_failures", 0, None),
        ("active_seats", 0, None)
    ]

    monthly_binary = ["churned", "churned_next_month", "product_incident"]

    errors += DataValidator.validate_numeric_ranges(df, monthly_rules)
    errors += DataValidator.validate_binary_fields(df, monthly_binary)

    if errors:
        raise ValueError("Monthly veri dogrulanamadi: " + "; ".join(errors))

    monthly_records = []

    for _, row in df.iterrows():
        monthly_data = MonthlyCustomerData(
            user_id=row["user_id"],
            month=convert_to_date(row["month"]),
            tenure_month=int(row["tenure_month"]),
            plan_type=str(row["plan_type"]),
            monthly_price=float(row["monthly_price"]),
            mrr=float(row["mrr"]),
            sessions=int(row["sessions"]),
            feature_usage_score=float(row["feature_usage_score"]),
            support_tickets=int(row["support_tickets"]),
            payment_failures=int(row["payment_failures"]),
            churned=bool(row["churned"]),
            churned_next_month=bool(row["churned_next_month"]),
            nps_score=int(row["nps_score"]),
            product_incident=bool(row["product_incident"]),
            active_seats=int(row["active_seats"])
        )

        monthly_records.append(monthly_data)

    return monthly_records
