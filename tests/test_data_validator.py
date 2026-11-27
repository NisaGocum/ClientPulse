
import sys
import pandas as pd

sys.path.append("src")

from validation.data_validator import DataValidator


# Verileri yukle
users = pd.read_parquet("data/users.parquet")
monthly = pd.read_parquet("data/user_monthly.parquet")


print("=== DATA VALIDATOR TESTLERI ===")


# 1. Zorunlu alan kontrolleri
user_required = list(users.columns.drop("churn_date"))
monthly_required = list(monthly.columns)

errors = DataValidator.validate_required_fields(users, user_required)
print("GECTI - Users zorunlu alanlari" if not errors else f"HATA - {errors}")

errors = DataValidator.validate_required_fields(monthly, monthly_required)
print("GECTI - Monthly zorunlu alanlari" if not errors else f"HATA - {errors}")


# 2. Benzersizlik kontrolleri
errors = DataValidator.validate_unique_users(users)
print("GECTI - Benzersiz user_id" if not errors else f"HATA - {errors}")

errors = DataValidator.validate_unique_monthly_records(monthly)
print("GECTI - Benzersiz aylik kayitlar" if not errors else f"HATA - {errors}")


# 3. Sayisal aralik kontrolleri
user_rules = [
    ("company_size", 1, None),
    ("seats_purchased", 1, None),
    ("discount_pct", 0, 60),
    ("feature_usage_score", 0, 100)
]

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

errors = DataValidator.validate_numeric_ranges(users, user_rules)
print("GECTI - Users sayisal kontrolleri" if not errors else f"HATA - {errors}")

errors = DataValidator.validate_numeric_ranges(monthly, monthly_rules)
print("GECTI - Monthly sayisal kontrolleri" if not errors else f"HATA - {errors}")


# 4. Ikili alan kontrolleri
user_binary = ["churned"]

monthly_binary = [
    "churned",
    "churned_next_month",
    "product_incident"
]

errors = DataValidator.validate_binary_fields(users, user_binary)
print("GECTI - Users ikili alanlar" if not errors else f"HATA - {errors}")

errors = DataValidator.validate_binary_fields(monthly, monthly_binary)
print("GECTI - Monthly ikili alanlar" if not errors else f"HATA - {errors}")


# 5. Churn tutarliligi
errors = DataValidator.validate_churn_consistency(users)
print("GECTI - Churn tutarliligi" if not errors else f"HATA - {errors}")


# 6. Foreign key kontrolu
errors = DataValidator.validate_foreign_keys(users, monthly)
print("GECTI - User ID iliskisi" if not errors else f"HATA - {errors}")


print("\n=== TESTLER TAMAMLANDI ===")
