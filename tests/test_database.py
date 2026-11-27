import sys
sys.path.append("src")

from data_loader import load_customer_profiles
from database.sqlite_database_manager import SQLiteDatabaseManager


customers = load_customer_profiles("data/users.parquet")

db = SQLiteDatabaseManager()
db.connect()
db.create_tables()

inserted_count = db.insert_customers(customers)

print("\n=== TOPLU VERI AKTARIMI ===")
print("Aktarilan musteri sayisi:", inserted_count)

result = db.connection.execute(
    "SELECT COUNT(*) AS total FROM customer_profiles"
).fetchone()

print("Veritabanindaki toplam musteri:", result["total"])

db.disconnect()