import sys
sys.path.append("src")

from database.sqlite_database_manager import SQLiteDatabaseManager


db = SQLiteDatabaseManager()
db.connect()

statistics = db.get_customer_statistics()

print("\n=== MUSTERI ISTATISTIKLERI ===")
print("Toplam musteri:", statistics["total_customers"])
print("Aktif musteri:", statistics["active_customers"])
print("Ayrilan musteri:", statistics["churned_customers"])

db.disconnect()