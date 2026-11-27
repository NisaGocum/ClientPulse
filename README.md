# ClientPulse
### SaaS Müşteri Kaybı Tahmin ve Karar Destek Sistemi

ClientPulse, SaaS şirketlerinin müşteri davranışlarını analiz ederek müşteri kaybı (Churn) riskini tahmin etmeyi ve müşteri yönetimi süreçlerini desteklemeyi amaçlayan bir karar destek sistemidir.

Proje, BM201 dersi kapsamında 4 kişilik bir ekip tarafından geliştirilmektedir.

## 1. Projenin Amacı

Sistemin temel amaçları:

- Müşteri verilerini toplamak ve düzenlemek.
- Müşteri bilgilerini doğrulamak ve yönetmek.
- Makine öğrenmesi ile müşteri kaybı riskini tahmin etmek.
- Tahmin sonuçlarını açıklamak.
- Müşteri kaybını azaltmaya yönelik öneriler sunmak.
- Kullanıcıya anlaşılır bir yönetim arayüzü sağlamak.

## 2. Kullanılan Teknolojiler

| Teknoloji | Kullanım Amacı |
|---|---|
| Python | Ana programlama dili |
| Pandas | Veri işleme |
| NumPy | Sayısal işlemler |
| PyArrow | Parquet dosyalarını okuma |
| PySide6 | Masaüstü kullanıcı arayüzü |
| SQLite | Müşteri verilerinin saklanması |
| Git & GitHub | Sürüm kontrolü ve ekip çalışması |

## 3. Veri Seti

Projede Hugging Face üzerinden alınan sentetik SaaS müşteri veri seti kullanılmaktadır.

**Veri seti:** `arti199919/synthetic-saas-churn-sample`

[Hugging Face Veri Seti](https://huggingface.co/datasets/arti199919/synthetic-saas-churn-sample)

Veri setindeki dosyalar:

| Dosya | Açıklama |
|---|---|
| `users.parquet` | Müşterilere ait temel bilgiler |
| `user_monthly.parquet` | Aylık müşteri aktivite ve gelir bilgileri |
| `schema.json` | Veri sütunları ve açıklamaları |
| `meta.json` | Veri seti hakkındaki meta bilgiler |

Veri setinin temel büyüklükleri:

- 5.000 müşteri kaydı
- 79.817 aylık müşteri kaydı
- Müşteri ve aylık kayıtlar `user_id` üzerinden ilişkilendirilir.

**Not:** Veri seti tamamen sentetiktir.

## 4. Proje Yapısı

```text
ClientPulse/
│
├── data/
│   ├── users.parquet
│   ├── user_monthly.parquet
│   ├── schema.json
│   └── meta.json
│
├── src/
│   ├── builders/
│   │   └── customer_profile_builder.py
│   │
│   ├── database/
│   │   └── sqlite_database_manager.py
│   │
│   ├── gui/
│   │   └── main_window.py
│   │
│   ├── models/
│   │   ├── customer_profile.py
│   │   └── monthly_customer_data.py
│   │
│   ├── validation/
│   │   └── data_validator.py
│   │
│   ├── data_loader.py
│   └── main.py
│
├── tests/
│   ├── test_customer_profile_builder.py
│   ├── test_data_validator.py
│   ├── test_database.py
│   └── test_statistics.py
│
├── .gitignore
└── README.md
```

## 5. Şu Ana Kadar Tamamlanan Çalışmalar

### Veri Alma ve Doğrulama

- Parquet dosyalarının Pandas ile okunması sağlandı.
- Veri sütunları ve veri tipleri incelendi.
- Eksik değer ve tekrar eden kayıt kontrolleri geliştirildi.
- Sayısal alanlar için minimum ve maksimum değer kontrolleri oluşturuldu.
- İkili (binary) alanlar için 0-1 doğrulaması eklendi.
- `churned` ve `churn_date` tutarlılık kontrolü geliştirildi.
- Müşteri tabloları arasındaki `user_id` ilişkisi kontrol edildi.

### Veri Modelleri

`CustomerProfile`:
- Müşterinin kimlik, şirket, abonelik, gelir, kullanım ve churn bilgilerini temsil eder.
- Toplam 22 alan içerir.

`MonthlyCustomerData`:
- Müşterinin aylık aktivite ve gelir bilgilerini temsil eder.
- Toplam 15 alan içerir.

### Builder Pattern

- `CustomerProfileBuilder` sınıfı oluşturuldu.
- Zincirleme metot çağrıları ile müşteri nesnelerinin oluşturulması sağlandı.
- Zorunlu alan kontrolleri eklendi.

### SQLite Veritabanı

`SQLiteDatabaseManager` sınıfı geliştirildi.

Tamamlanan işlemler:
- Veritabanı bağlantısı ve bağlantının kapatılması
- Tablo oluşturma
- Tekil müşteri ekleme
- Toplu müşteri ekleme
- Müşteri listeleme
- Müşteri güncelleme
- Müşteri silme
- Müşteri istatistiklerini sorgulama

Mevcut veritabanı istatistikleri:

| İstatistik | Değer |
|---|---:|
| Toplam müşteri | 5000 |
| Aktif müşteri | 3869 |
| Ayrılan müşteri | 1131 |

### PySide6 Kullanıcı Arayüzü

Mevcut masaüstü arayüzünde:

- Toplam müşteri sayısı gösterilir.
- Aktif müşteri sayısı gösterilir.
- Ayrılan müşteri sayısı gösterilir.
- SQLite üzerinden müşteri listesi yüklenir.
- Müşteri seçildiğinde profil özeti görüntülenir.
- Profil özeti kapatılıp tekrar açılabilir.
- Uygulama kapatıldığında SQLite bağlantısı düzgün şekilde sonlandırılır.

## 6. Kurulum ve Çalıştırma

### Gereksinimler

- Python 3.12
- Git
- VS Code (önerilir)

### 1. Projeyi bilgisayara indirme

```bash
git clone https://github.com/veratardan/ClientPulse.git
```

Proje klasörüne girin:

```bash
cd ClientPulse
```

### 2. Sanal ortam oluşturma

Windows PowerShell:

```powershell
py -3.12 -m venv .venv
```

Sanal ortamı etkinleştirin:

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Gerekli kütüphaneleri yükleme

```bash
pip install pandas numpy pyarrow PySide6
```

**Not:** SQLite ve ABC Python standart kütüphaneleridir; ayrıca yüklenmeleri gerekmez.

### 4. Uygulamayı çalıştırma

Proje ana klasöründeyken:

```bash
python src/main.py
```

## 7. Testler

Projede veri doğrulama, Builder Pattern, SQLite ve istatistik işlemleri için test dosyaları bulunmaktadır.

Testleri çalıştırmak için:

```bash
python tests/test_data_validator.py
python tests/test_statistics.py
python tests/test_database.py
python tests/test_customer_profile_builder.py
```

Veri yükleme kontrolü:

```powershell
python -c "import sys; sys.path.append('src'); from data_loader import load_customer_profiles, load_monthly_data; customers=load_customer_profiles('data/users.parquet'); monthly=load_monthly_data('data/user_monthly.parquet'); print('Musteriler:', len(customers)); print('Aylik kayitlar:', len(monthly))"
```

Beklenen sonuç:

- Müşteriler: 5000
- Aylık kayıtlar: 79817

## 8. Ekip Çalışması ve Geliştirme Alanları

Proje dört kişilik bir ekip tarafından geliştirilmektedir.

Her ekip üyesi kendi sorumluluk alanındaki modülleri geliştirmekte, tamamlanan modüller daha sonra birleştirilmektedir.

**Kişi 1 – Veri Altyapısı ve Kullanıcı Arayüzü**
- Veri alma ve doğrulama
- CustomerProfile
- Builder Pattern
- SQLite veri işlemleri
- PySide6 müşteri listesi ve profil özeti

**Kişi 2 – Makine Öğrenmesi**
- Model eğitimi
- Model değerlendirme
- Performans ölçümleri

**Kişi 3 – Tahmin ve Açıklama**
- Model tahminlerinin uygulanması
- Tahmin sonuçlarının açıklanması
- Decorator Pattern

**Kişi 4 – Öneri ve Bildirim Sistemi**
- Müşteriye yönelik öneriler
- Strategy Pattern
- Observer Pattern
- Bildirim mekanizması

## 9. Geliştirme Durumu

Kişi 1'in veri altyapısı, müşteri modelleri, Builder Pattern, SQLite işlemleri ve temel PySide6 müşteri yönetim ekranları tamamlanmıştır.

Projenin diğer modülleri ve ekip entegrasyonu geliştirme aşamasındadır.

---

**Ders:** BM201  
**Proje:** ClientPulse  
**GitHub:** https://github.com/veratardan/ClientPulse