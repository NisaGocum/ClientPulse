
import pandas as pd


class DataValidator:

    @staticmethod
    def validate_required_fields(df, fields):
        """Zorunlu alanlarda boş değer olup olmadığını kontrol eder."""
        errors = []

        for field in fields:
            if field not in df.columns:
                errors.append(f"Eksik sutun: {field}")
            elif df[field].isnull().any():
                errors.append(f"{field} sutununda bos deger var.")

        return errors

    @staticmethod
    def validate_unique_users(df):
        """Musteri kimliklerinin benzersizligini kontrol eder."""
        if df["user_id"].duplicated().any():
            return ["Tekrarlanan user_id bulundu."]

        return []

    @staticmethod
    def validate_unique_monthly_records(df):
        """Ayni musteri ve ay icin birden fazla kayit olup olmadigini kontrol eder."""
        if df.duplicated(subset=["user_id", "month"]).any():
            return ["Tekrarlanan (user_id, month) kaydi bulundu."]

        return []

    @staticmethod
    def validate_numeric_ranges(df, rules):
        """Sayisal alanlarin belirlenen araliklarda olup olmadigini kontrol eder."""
        errors = []

        for field, min_value, max_value in rules:
            if field not in df.columns:
                errors.append(f"Eksik sayisal sutun: {field}")
                continue

            if df[field].isnull().any():
                errors.append(f"{field} sutununda bos deger var.")
                continue

            if (df[field] < min_value).any():
                errors.append(f"{field} minimum degerin altinda.")

            if max_value is not None and (df[field] > max_value).any():
                errors.append(f"{field} maksimum degerin ustunde.")

        return errors

    @staticmethod
    def validate_binary_fields(df, fields):
        """0 ve 1 disinda deger bulunup bulunmadigini kontrol eder."""
        errors = []

        for field in fields:
            if field not in df.columns:
                errors.append(f"Eksik ikili sutun: {field}")
                continue

            if not df[field].isin([0, 1]).all():
                errors.append(f"{field} yalnizca 0 veya 1 icermelidir.")

        return errors

    @staticmethod
    def validate_churn_consistency(df):
        """Churn durumu ile churn tarihinin tutarliligini kontrol eder."""
        if "churned" not in df.columns or "churn_date" not in df.columns:
            return ["Churn kontrolu icin gerekli sutunlar eksik."]

        invalid = (
            ((df["churned"] == 0) & df["churn_date"].notna())
            | ((df["churned"] == 1) & df["churn_date"].isna())
        )

        if invalid.any():
            return ["churned ve churn_date alanlari tutarsiz."]

        return []

    @staticmethod
    def validate_foreign_keys(users_df, monthly_df):
        """Aylik kayitlarda bulunan user_id degerlerinin users tablosunda bulunmasini kontrol eder."""
        if "user_id" not in users_df.columns or "user_id" not in monthly_df.columns:
            return ["user_id sutunu eksik."]

        user_ids = set(users_df["user_id"])
        monthly_ids = set(monthly_df["user_id"])

        if not monthly_ids.issubset(user_ids):
            return ["Aylik kayitlarda users tablosunda bulunmayan user_id var."]

        return []
