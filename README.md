
# ClientPulse

SaaS müşteri davranışlarını analiz ederek müşteri kaybı (Churn) riskini tahmin etmeyi ve müşteri yönetimi süreçlerini desteklemeyi amaçlayan karar destek sistemi.

Proje, BM201 İleri Programlama dersi kapsamında 4 kişilik bir ekip tarafından geliştirilmiştir.

## Gereksinimler

Kodun çalışması için sisteminizde aşağıdakilerin kurulu olması gerekir:

1. **Python:**
   - Python 3.12 veya 3.13
   - Sanal ortam (`.venv`) kullanımı önerilir.

2. **IDE / Editör:**
   - Visual Studio Code önerilmektedir.

3. **Gerekli Kütüphaneler:**
   - `pandas`, `numpy`, `pyarrow` ve `scikit-learn` paketlerinin yüklü olması gerekir.
   - Masaüstü arayüzü için `PySide6` kurulmalıdır (`sqlite3` Python standart kütüphanesinde dahildir).

## Veri Seti

Projede Hugging Face üzerinden alınan sentetik SaaS müşteri veri seti kullanılmaktadır.

* **Veri seti:** `arti199919/synthetic-saas-churn-sample` ([Hugging Face Veri Seti](https://huggingface.co/datasets/arti199919/synthetic-saas-churn-sample))
* `data/users.parquet`: 5.000 müşteri kaydı
* `data/user_monthly.parquet`: 79.817 aylık müşteri kaydı (`user_id` üzerinden ilişkilidir)
* `data/schema.json` ve `data/meta.json`: Şema ve meta veriler

> **Not:** Veri seti tamamen sentetiktir.

## Projeyi Çalıştırma

### 1. Projeyi bilgisayara indirme

```bash
git clone [https://github.com/veratardan/ClientPulse.git](https://github.com/veratardan/ClientPulse.git)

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
pip install pandas numpy pyarrow scikit-learn PySide6

```

**Not:** SQLite ve ABC Python standart kütüphaneleridir; ayrıca yüklenmeleri gerekmez.

### 4. Uygulamayı çalıştırma

Proje ana klasöründeyken:

```powershell
$env:PYTHONPATH="src"; .\.venv\Scripts\python.exe src\main.py

```

## Testlerin Çalıştırılması

Sistemdeki veri doğrulama, veritabanı işlemleri, tasarım desenleri ve risk tahmin tutarlılığını doğrulamak için birim testlerini çalıştırabilirsiniz:

```powershell
$env:PYTHONPATH="src"; .\.venv\Scripts\python.exe -m unittest discover -s tests -v

```

---

## Geliştirme Ekibi ve Modül Dağılımı

* **Veri Altyapısı ve Ana Arayüz:** Parquet veri yükleme, doğrulama kuralları, `CustomerProfileBuilder`, SQLite veritabanı yönetimi ve PySide6 ana pencere altyapısı.
* **Makine Öğrenmesi Modelleme:** Churn tahmin modelinin eğitimi, değerlendirilmesi ve ilk `RiskDashboard` bileşeni.
* **Tahmin Servisi, Açıklanabilirlik ve Decorator:** `RiskPredictionService` (Singleton), öznitelik bazlı risk nedenleri, `RiskProfileDecorator`, ana ekran risk analizi kartı ve birim testleri.
* **Öneri ve Bildirim Sistemi:** Risk neden kodlarına (`reason_codes`) dayalı müşteri elde tutma aksiyonları ve bildirim mekanizması (*Strategy* & *Observer* desenleri).

---

**Ders:** BM201

**Proje:** ClientPulse

**GitHub:** https://github.com/veratardan/ClientPulse

