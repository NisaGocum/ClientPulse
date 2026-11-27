import sqlite3


class SQLiteDatabaseManager:

    def __init__(self, db_path="clientpulse.db"):
        self.db_path = db_path
        self.connection = None

    def connect(self):
        """SQLite veritabanina baglanti kurar."""
        try:
            self.connection = sqlite3.connect(self.db_path)
            self.connection.row_factory = sqlite3.Row
            print("SQLite veritabanina baglanildi.")
            return self.connection

        except sqlite3.Error as error:
            print("Veritabani baglanti hatasi:", error)
            raise

    def disconnect(self):
        """Veritabani baglantisini kapatir."""
        if self.connection:
            self.connection.close()
            self.connection = None
            print("Veritabani baglantisi kapatildi.")

    def create_tables(self):
        """Musteri profilleri tablosunu olusturur."""

        if self.connection is None:
            raise RuntimeError("Once veritabanina baglanmalisiniz.")

        query = """
        CREATE TABLE IF NOT EXISTS customer_profiles (
            user_id TEXT PRIMARY KEY,
            signup_date TEXT NOT NULL,
            country TEXT NOT NULL,
            company_size INTEGER NOT NULL,
            industry TEXT NOT NULL,
            plan_type TEXT NOT NULL,
            monthly_price REAL NOT NULL,
            billing_period TEXT NOT NULL,
            seats_purchased INTEGER NOT NULL,
            discount_pct REAL NOT NULL,
            payment_method TEXT NOT NULL,
            total_revenue REAL NOT NULL,
            ltv_12m REAL NOT NULL,
            sessions_per_month INTEGER NOT NULL,
            feature_usage_score REAL NOT NULL,
            support_tickets INTEGER NOT NULL,
            payment_failures INTEGER NOT NULL,
            last_active_date TEXT NOT NULL,
            churned INTEGER NOT NULL,
            churn_date TEXT,
            tenure_months INTEGER NOT NULL,
            acquisition_channel TEXT NOT NULL
        )
        """

        try:
            self.connection.execute(query)
            self.connection.commit()
            print("customer_profiles tablosu hazir.")

        except sqlite3.Error as error:
            print("Tablo olusturma hatasi:", error)
            raise

    def insert_customer(self, customer):
        """CustomerProfile nesnesini veritabanina kaydeder."""

        if self.connection is None:
            raise RuntimeError("Once veritabanina baglanmalisiniz.")

        query = """
        INSERT INTO customer_profiles (
            user_id, signup_date, country, company_size, industry,
            plan_type, monthly_price, billing_period, seats_purchased,
            discount_pct, payment_method, total_revenue, ltv_12m,
            sessions_per_month, feature_usage_score, support_tickets,
            payment_failures, last_active_date, churned, churn_date,
            tenure_months, acquisition_channel
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """

        values = (
            customer.user_id,
            customer.signup_date.isoformat(),
            customer.country,
            customer.company_size,
            customer.industry,
            customer.plan_type,
            customer.monthly_price,
            customer.billing_period,
            customer.seats_purchased,
            customer.discount_pct,
            customer.payment_method,
            customer.total_revenue,
            customer.ltv_12m,
            customer.sessions_per_month,
            customer.feature_usage_score,
            customer.support_tickets,
            customer.payment_failures,
            customer.last_active_date.isoformat(),
            int(customer.churned),
            customer.churn_date.isoformat() if customer.churn_date else None,
            customer.tenure_months,
            customer.acquisition_channel
        )

        try:
            self.connection.execute(query, values)
            self.connection.commit()
            return True

        except sqlite3.Error as error:
            print("Musteri kaydetme hatasi:", error)
            raise

    def get_all_customers(self):
        """Veritabanindaki tum musterileri getirir."""

        if self.connection is None:
            raise RuntimeError("Once veritabanina baglanmalisiniz.")

        try:
            cursor = self.connection.execute(
                "SELECT * FROM customer_profiles ORDER BY user_id"
            )

            return cursor.fetchall()

        except sqlite3.Error as error:
            print("Musteri listeleme hatasi:", error)
            raise

    def update_customer_plan(self, user_id, new_plan):
        """Musterinin abonelik planini gunceller."""

        if self.connection is None:
            raise RuntimeError("Once veritabanina baglanmalisiniz.")

        query = """
        UPDATE customer_profiles
        SET plan_type = ?
        WHERE user_id = ?
        """

        try:
            cursor = self.connection.execute(
                query,
                (new_plan, user_id)
            )

            self.connection.commit()

            return cursor.rowcount > 0

        except sqlite3.Error as error:
            print("Musteri guncelleme hatasi:", error)
            raise

    def delete_customer(self, user_id):
        """Musteriyi user_id degerine gore siler."""

        if self.connection is None:
            raise RuntimeError("Once veritabanina baglanmalisiniz.")

        query = """
        DELETE FROM customer_profiles
        WHERE user_id = ?
        """

        try:
            cursor = self.connection.execute(
                query,
                (user_id,)
            )

            self.connection.commit()

            return cursor.rowcount > 0

        except sqlite3.Error as error:
            print("Musteri silme hatasi:", error)
            raise

    def insert_customers(self, customers):
        """Birden fazla musteriyi veritabanina kaydeder."""

        if self.connection is None:
            raise RuntimeError("Once veritabanina baglanmalisiniz.")

        query = """
        INSERT INTO customer_profiles (
            user_id, signup_date, country, company_size, industry,
            plan_type, monthly_price, billing_period, seats_purchased,
            discount_pct, payment_method, total_revenue, ltv_12m,
            sessions_per_month, feature_usage_score, support_tickets,
            payment_failures, last_active_date, churned, churn_date,
            tenure_months, acquisition_channel
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """

        values = [
            (
                c.user_id,
                c.signup_date.isoformat(),
                c.country,
                c.company_size,
                c.industry,
                c.plan_type,
                c.monthly_price,
                c.billing_period,
                c.seats_purchased,
                c.discount_pct,
                c.payment_method,
                c.total_revenue,
                c.ltv_12m,
                c.sessions_per_month,
                c.feature_usage_score,
                c.support_tickets,
                c.payment_failures,
                c.last_active_date.isoformat(),
                int(c.churned),
                c.churn_date.isoformat() if c.churn_date else None,
                c.tenure_months,
                c.acquisition_channel
            )
            for c in customers
        ]

        try:
            self.connection.executemany(query, values)
            self.connection.commit()

            return len(values)

        except sqlite3.Error as error:
            self.connection.rollback()
            print("Toplu musteri kaydetme hatasi:", error)
            raise

    def get_customer_statistics(self):
        """Musteri istatistiklerini getirir."""

        if self.connection is None:
            raise RuntimeError("Once veritabanina baglanmalisiniz.")

        query = """
        SELECT
            COUNT(*) AS total_customers,
            SUM(CASE WHEN churned = 0 THEN 1 ELSE 0 END) AS active_customers,
            SUM(CASE WHEN churned = 1 THEN 1 ELSE 0 END) AS churned_customers
        FROM customer_profiles
        """

        try:
            result = self.connection.execute(query).fetchone()

            return {
                "total_customers": result["total_customers"],
                "active_customers": result["active_customers"],
                "churned_customers": result["churned_customers"]
            }

        except sqlite3.Error as error:
            print("Istatistik sorgulama hatasi:", error)
            raise