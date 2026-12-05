# ClientPulse
### SaaS Müşteri Kaybı Tahmin ve Karar Destek Sistemi

```markdown
# ClientPulse — SaaS Müşteri Kaybı (Churn) Tahmin ve Karar Destek Sistemi

**ClientPulse**, SaaS (Hizmet Olarak Yazılım) şirketlerinin müşteri davranışlarını analiz ederek müşteri kaybı (*churn*) riskini erken aşamada tahmin etmeyi, riskin arkasındaki temel nedenleri açıklamayı ve proaktif elde tutma süreçlerini desteklemeyi amaçlayan masaüstü tabanlı bir karar destek sistemidir.

Gazi Üniversitesi Bilgisayar Mühendisliği **BM201 İleri Programlama** dersi kapsamında geliştirilen bu proje; veri mühendisliği, makine öğrenmesi, yazılım tasarım desenleri (*Design Patterns*) ve masaüstü arayüz mimarisini uçtan uca bir araya getirir.

---

## Temel Özellikler

* **Veri Alma ve Doğrulama:** Parquet formatındaki ham müşteri ve aylık kullanım verilerini doğrular, tutarlılık kontrollerinden geçirir ve yerel SQLite veritabanına aktarır.
* **Makine Öğrenmesi Tabanlı Risk Tahmini:** Müşteri kullanım sıklığı, özellik benimseme skoru, destek talepleri, ödeme sorunları ve memnuniyet (NPS) gibi metrikleri analiz ederek her müşteri için ayrılma risk skoru üretir.
* **Açıklanabilir Yapay Zekâ (Explainable Risk):** Yalnızca risk skoru vermekle kalmaz; riski artıran en önemli 3 etkeni, katkı ağırlıklarını ve standartlaştırılmış neden kodlarını (`LOW_USAGE`, `PAYMENT_ISSUE`, `HIGH_SUPPORT_TICKETS`, `LOW_FEATURE_ADOPTION`, `LOW_SATISFACTION`) sunar.
* **Tasarım Desenleri Odaklı Mimari:**
  * **Builder Pattern (`CustomerProfileBuilder`):** Karmaşık müşteri nesnelerinin adım adım ve doğrulamalı oluşturulması.
  * **Singleton Pattern (`RiskPredictionService`):** Tüm uygulama genelinde tek merkezden tutarlı model çıkarımı ve önbellekleme.
  * **Decorator Pattern (`RiskProfileDecorator`):** Mevcut `CustomerProfile` nesnelerini bozmadan dinamik olarak risk skoru, düzeyi, etiketler ve aksiyon kodlarıyla zenginleştirme.
* **Masaüstü Yönetim Arayüzü (PySide6):**
  * Toplam, aktif ve ayrılan müşteri istatistik kartları.
  * Müşteri tablosu üzerinden tek tıkla profil ve renk kodlu risk analizi inceleme paneli.
  * Tüm aktif müşterilerin risk dağılımını ve detaylarını gösteren **Risk Dashboard** ekranı.

---

## Kullanılan Teknolojiler

| Teknoloji | Kullanım Amacı |
| :--- | :--- |
| **Python 3.12** | Ana geliştirme dili |
| **Pandas & NumPy** | Veri işleme, öznitelik mühendisliği ve sayısal analiz |
| **PyArrow** | Parquet veri dosyalarının okunması |
| **Scikit-learn / Joblib** | Müşteri kaybı tahmin modelinin eğitimi ve çıkarımı |
| **PySide6 (Qt)** | Masaüstü grafiksel kullanıcı arayüzü (GUI) |
| **SQLite (`sqlite3`)** | Müşteri kayıtlarının kalıcı olarak saklanması ve sorgulanması |
| **Git & GitHub** | Sürüm kontrolü ve ekip içi dal (branch) yönetimi |

---

## Veri Seti

Sistem, Hugging Face üzerinde yer alan sentetik SaaS müşteri veri setini (`arti199919/synthetic-saas-churn-sample`) temel alır:

* **`data/users.parquet`:** 5.000 müşteriye ait demografik, abonelik, plan, gelir ve genel durum bilgileri.
* **`data/user_monthly.parquet`:** Aynı müşterilere ait 79.817 satırlık aylık oturum, özellik kullanımı, destek talebi ve ödeme geçmişi kayıtları.
* **`data/schema.json` & `data/meta.json`:** Veri şeması ve sütun açıklamaları.

*(Not: Veri seti tamamen sentetiktir ve `user_id` anahtarı üzerinden ilişkilendirilir.)*

---

## Proje Mimarisi

```text
ClientPulse/
├── data/
│   ├── users.parquet
│   ├── user_monthly.parquet
│   ├── schema.json
│   └── meta.json
├── models/
│   └── ...                             # Eğitilmiş ML model dosyaları ve metrikleri
├── src/
│   ├── builders/
│   │   └── customer_profile_builder.py # Builder Pattern ile profil oluşturma
│   ├── database/
│   │   └── sqlite_database_manager.py  # SQLite CRUD ve istatistik işlemleri
│   ├── decorators/
│   │   └── risk_profile_decorator.py   # Decorator Pattern ile risk zenginleştirme
│   ├── gui/
│   │   └── main_window.py              # Ana masaüstü yönetim arayüzü
│   ├── ml/
│   │   └── risk_dashboard.py           # Toplu risk analizi ve tahmin ekranı
│   ├── models/
│   │   ├── customer_profile.py         # Müşteri profil veri modeli (22 alan)
│   │   └── monthly_customer_data.py    # Aylık aktivite veri modeli (15 alan)
│   ├── services/
│   │   └── risk_prediction_service.py  # Singleton tahmin ve açıklama servisi
│   ├── validation/
│   │   └── data_validator.py           # Veri tutarlılık ve sınır kontrolleri
│   ├── data_loader.py                  # Parquet veri yükleyici
│   └── main.py                         # Uygulama giriş noktası
├── tests/
│   ├── test_customer_profile_builder.py
│   ├── test_data_validator.py
│   ├── test_database.py
│   ├── test_risk_prediction.py
│   └── test_statistics.py
├── .gitignore
└── README.md

```

---

## Kurulum ve Çalıştırma

### 1. Projeyi Klonlayın ve Sanal Ortam Oluşturun

```powershell
git clone [https://github.com/veratardan/ClientPulse.git](https://github.com/veratardan/ClientPulse.git)
cd ClientPulse

py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1

```

### 2. Gerekli Bağımlılıkları Yükleyin

```powershell
pip install pandas numpy pyarrow PySide6 scikit-learn joblib

```

### 3. Yerel SQLite Veritabanını Hazırlayın (İlk Kurulumda Tek Seferlik)

Ham Parquet verilerini yerel `clientpulse.db` veritabanına aktarmak için şu komutu çalıştırın:

```powershell
python -c "import sys; sys.path.append('src'); from data_loader import load_customer_profiles; from database.sqlite_database_manager import SQLiteDatabaseManager; db = SQLiteDatabaseManager(); db.connect(); db.create_tables(); customers = load_customer_profiles('data/users.parquet'); db.insert_customers(customers); db.disconnect(); print('5000 musteri veritabanina yuklendi!')"

```

### 4. Uygulamayı Başlatın

```powershell
$env:PYTHONPATH="src"; python src/main.py

```

---

## Testlerin Çalıştırılması

Sistemdeki veri doğrulama, veritabanı işlemleri, tasarım desenleri ve risk tahmin tutarlılığını doğrulamak için birim testlerini çalıştırabilirsiniz:

```powershell
python tests/test_data_validator.py
python tests/test_customer_profile_builder.py
python tests/test_database.py
python tests/test_statistics.py
python tests/test_risk_prediction.py

```

---

## Geliştirme Ekibi ve Modül Dağılımı

* **Veri Altyapısı ve Ana Arayüz:** Parquet veri yükleme, doğrulama kuralları, `CustomerProfileBuilder`, SQLite veritabanı yönetimi ve PySide6 ana pencere altyapısı.
* **Makine Öğrenmesi Modelleme:** Churn tahmin modelinin eğitimi, değerlendirilmesi ve ilk `RiskDashboard` bileşeni.
* **Tahmin Servisi, Açıklanabilirlik ve Decorator:** `RiskPredictionService` (Singleton), öznitelik bazlı risk nedenleri, `RiskProfileDecorator`, ana ekran risk analizi kartı ve birim testleri.
* **Öneri ve Bildirim Sistemi:** Risk neden kodlarına (`reason_codes`) dayalı müşteri elde tutma aksiyonları ve bildirim mekanizması (*Strategy* & *Observer* desenleri).

```

**Ders:** BM201  
**Proje:** ClientPulse  
**GitHub:** https://github.com/veratardan/ClientPulse
