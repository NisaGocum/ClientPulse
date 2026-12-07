import os
import sys
import tempfile

sys.path.append("src")

from data_loader import load_customer_profiles
from database.sqlite_database_manager import SQLiteDatabaseManager


def run_test() -> None:
    customers = load_customer_profiles("data/users.parquet")

    fd, temp_db_path = tempfile.mkstemp(suffix=".db")
    os.close(fd)

    db = SQLiteDatabaseManager(db_path=temp_db_path)
    try:
        db.connect()
        db.create_tables()

        inserted_count = db.insert_customers(customers)

        print("\n=== TOPLU VERI AKTARIMI ===")
        print("Aktarilan musteri sayisi:", inserted_count)

        result = db.connection.execute(
            "SELECT COUNT(*) AS total FROM customer_profiles"
        ).fetchone()

        print("Veritabanindaki toplam musteri:", result["total"])
    finally:
        db.disconnect()
        if os.path.exists(temp_db_path):
            os.remove(temp_db_path)


if __name__ == "__main__":
    run_test()