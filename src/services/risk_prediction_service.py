import joblib
import numpy as np
import pandas as pd
from pathlib import Path
from typing import Dict, List, Optional, Any

 #Oluşturulan musteri ve aylik veri kalip sınıflarını iceri aktariyoruz.
from models.customer_profile import CustomerProfile
from models.monthly_customer_data import MonthlyCustomerData

 #Ana proje klasorunu buluyoruz.
ROOT = Path(__file__).resolve().parents[2]

class RiskPredictionService:
    """
    Bu sinif;
    Eğitilen yapayzeka modelini belleğe yukler, müsteri verilerini modelin anlayacagi formata cevirir
    Musteri ayrilma skorunu hesaplayarak en önemli risk ndenini bulup aciklama uretir.
    Singleton tasarım deseni ile uygulama boyunca bu siniftan kaç kezcagirilirsa cagirilsin,
    yapay zeka modeli bilgisayarin RAM'ine sadece 1 kez yuklenir.
    """
    _instance = None

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:               #Bu servisten hiç oluşmamışsa yeni oluşturur.
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
          #daha önce oluşturulmuşsa var olanı döndür.  
        return cls._instance

    def __init__(self, model_path: Optional[Path] = None, monthly_data_path: Optional[Path] = None):
         #Model verileri yüklendiyse, tekrar yüklememek için kontrol ediyoruz.
        if self._initialized:
            return

         #Model dosyasinin ve aylik musteri verisinin bilgisayarimizdaki yolunu belirliyoruz.
        self.model_path = Path(model_path) if model_path else ROOT / "models/churn_model.joblib"
        self.monthly_data_path = Path(monthly_data_path) if monthly_data_path else ROOT / "data/user_monthly.parquet"

         #Kaydedilen paketi aciyoruz (icinde model, sutun isimleri ve esik degeri var)
        saved = joblib.load(self.model_path)
        self.pipeline = saved["model"]                    # Veriyi olcekleyen ve tahmin yapan ana makine ogrenmesi boru hatti
        self.features: List[str] = saved["features"]      # Modelin bekledigi 8 ozelligin tam sirasi
        self.threshold: float = float(saved["threshold"]) # Yuksek risk siniri 

         # Modelin icindeki iki parcayi ayri ayri degiskenlere aliyoruz
        self.scaler = self.pipeline.named_steps["scaler"]         # Sayilari standart olcege getiren parca
        self.classifier = self.pipeline.named_steps["classifier"] # Asil tahmini yapan Lojistik Regresyon modeli
        self.coefficients: np.ndarray = self.classifier.coef_[0]  # Her bir ozelligin riske ne kadar etki ettigini gosteren agirlik katsayilari

         # Her musterinin en son aydaki durumunu hizlica bulabilmek icin hafizada bir sozluk tutuyoruz
        self._latest_monthly_map: Dict[str, Dict[str, Any]] = {}
        if self.monthly_data_path.exists():
            df = pd.read_parquet(self.monthly_data_path)
             # Tarihe gore siralayip her musteri icin sadece en son ayin kaydini birakiyoruz
            df = df.sort_values("month").drop_duplicates(subset="user_id", keep="last")
             # Musteri numarasini anahtar yaparak hizli arama sozlugune ceviriyoruz
            self._latest_monthly_map = df.set_index("user_id").to_dict(orient="index")

        """ Teknik sutun isimlerini:
        1) Kullanılacak standart KODA (ornegin LOW_USAGE)
        2) Ekranda gorunecek kisa ETIKET
        3) Kullanicinin anlayacagi ACIKLAMA CUMLESINE ceviren sozluk"""
        self._feature_metadata = {
            "sessions": (
                "LOW_USAGE",
                "Low usage",
                lambda val: f"{int(val)} sessions logged in the last 30 days"
            ),
            "feature_usage_score": (
                "LOW_FEATURE_ADOPTION",
                "Low feature adoption",
                lambda val: f"Feature usage score is {val:.1f}/100"
            ),
            "support_tickets": (
                "HIGH_SUPPORT_TICKETS",
                "Frequent / unresolved support tickets",
                lambda val: f"{int(val)} support tickets opened recently"
            ),
            "payment_failures": (
                "PAYMENT_ISSUE",
                "Payment issue",
                lambda val: f"{int(val)} failed payment attempts recorded"
            ),
            "nps_score": (
                "LOW_SATISFACTION",
                "Low satisfaction (NPS)",
                lambda val: f"Customer satisfaction (NPS) score is {int(val)}/10"
            ),
            "active_seats": (
                "LOW_SEAT_UTILIZATION",
                "Low seat utilization",
                lambda val: f"Active seats used: {int(val)}"
            ),
            "tenure_month": (
                "EARLY_TENURE_RISK",
                "Early tenure risk",
                lambda val: f"Subscription tenure is at month {int(val)}"
            ),
            "monthly_price": (
                "HIGH_PRICE_SENSITIVITY",
                "High subscription cost",
                lambda val: f"Monthly subscription price is ${val:.2f}"
            ),
        }

         #Yukleme isleminin bittigini isaretliyoruz ki bir daha calismasin
        self._initialized = True

    def _determine_risk_level(self, risk_score: float) -> str:
         #Hesaplanan 0-1 arasi risk skoruna bakarak musteriyi High veya Low olarak siniflandirir.
        return "High" if risk_score >= self.threshold else "Low"

    def _build_feature_row(
        self,
        user_id: str,
        profile: Optional[CustomerProfile] = None,
        monthly_data: Optional[MonthlyCustomerData] = None
    ) -> Dict[str, float]:
        """
        Yapay zeka modelinin tahmin yapabilmesi icin ihtiyac duydugu 8 sayisal degeri
        eksiksiz ve tam dogru sirada bir araya getirir.
        """
         #Eger disaridan dogrudan aylik veri nesnesi verildiyse onu kullan
        if monthly_data is not None:
            source = {
                "sessions": monthly_data.sessions,
                "feature_usage_score": monthly_data.feature_usage_score,
                "support_tickets": monthly_data.support_tickets,
                "payment_failures": monthly_data.payment_failures,
                "nps_score": monthly_data.nps_score,
                "active_seats": monthly_data.active_seats,
                "tenure_month": monthly_data.tenure_month,
                "monthly_price": monthly_data.monthly_price,
            }
         #Hafizadaki son aylik kayitlar haritasinda bu musteri varsa oradan al
        elif user_id in self._latest_monthly_map:
            source = self._latest_monthly_map[user_id]
         #Sadece genel musteri profili verildiyse mevcut alanlari eslestir
        elif profile is not None:
            source = {
                "sessions": profile.sessions_per_month,
                "feature_usage_score": profile.feature_usage_score,
                "support_tickets": profile.support_tickets,
                "payment_failures": profile.payment_failures,
                 #Genel profilde memnuniyet puani olmadigi icin notr (5) kabul edilir
                "nps_score": 5,
                "active_seats": profile.seats_purchased,
                "tenure_month": profile.tenure_months,
                "monthly_price": profile.monthly_price,
            }
        else:
            raise ValueError(f"Customer data not found: {user_id}")

         #Tum degerleri modelin bekledigi 8 sutun sirasina gore ondalikli sayiya cevirip dondur
        return {feat: float(source[feat]) for feat in self.features}

    def predict_for_user(
        self,
        user_id: str,
        profile: Optional[CustomerProfile] = None,
        monthly_data: Optional[MonthlyCustomerData] = None,
        top_n: int = 3
    ) -> Dict[str, Any]:
        """
        Bir musteri icin: Ayrilma risk skorunu hesaplar, risk seviyesini (High/Low) belirler,
        riski artiran en onemli 3 sebebi ve insan dilindeki aciklamalarini cikarir.
        """
         #Musterinin 8 ozelligini hazirla ve tek satirlik bir tabloya donustur
        feature_dict = self._build_feature_row(user_id, profile, monthly_data)
        X_df = pd.DataFrame([feature_dict], columns=self.features)

         #Modelden ayrilma olasiligini al
        risk_score = float(self.pipeline.predict_proba(X_df)[0, 1])
        risk_level = self._determine_risk_level(risk_score)

         #Musterinin degerlerini egitimdeki standart olcege ceviriyoruz
        scaled_values = self.scaler.transform(X_df)[0]
         #Olceklenmis deger ile model katsayisini carparak her ozelligin riski ne kadar ittirdigini buluyoruz
        contributions = scaled_values * self.coefficients

        factors = []
        for idx, feat_name in enumerate(self.features):
            contrib = float(contributions[idx])   #Teknik katki puani (+ ise riski artiriyor, - ise azaltiyor)
            raw_val = feature_dict[feat_name]     #Musterinin gercek ham degeri
            code, label, formatter = self._feature_metadata[feat_name]

            factors.append({
                "feature": feat_name,
                "code": code,
                "label": label,                   # Ekranda gorunecek etiket
                "raw_value": raw_val,
                "contribution": round(contrib, 4),
                "evidence_text": formatter(raw_val), # Dayanak deger 
                "explanation": f"{formatter(raw_val)} — increased risk score"
            })

         #Sadece risk skorunu yukari iten etkenleri filtrele
        positive_factors = [f for f in factors if f["contribution"] > 0]
         #En cok risk artiran etken en basta olacak sekilde buyukten kucuge sirala
        positive_factors.sort(key=lambda item: item["contribution"], reverse=True)

         #Eger musterinin riskini artiran hicbir etken yoksa, en yuksek degerli olanlari al
        if not positive_factors:
            factors.sort(key=lambda item: item["contribution"], reverse=True)
            top_factors = factors[:top_n]
        else:
             # En etkili ilk 3 etkeni sec
            top_factors = positive_factors[:top_n]

         #Tum sonuclari duzenli bir paket halinde dondur
        return {
            "user_id": user_id,
            "risk_score": round(risk_score, 4),
            "risk_level": risk_level,
            "is_high_risk": risk_score >= self.threshold,
            "threshold": self.threshold,
            "top_factors": top_factors,
            "reason_codes": [f["code"] for f in top_factors],
            "risk_labels": [f["label"] for f in top_factors],
        }

    def predict_all_active_dashboard(self) -> pd.DataFrame:
        """
        Risk Panosu (RiskDashboard) acildiginda tum aktif musterilerin skorlarini
        tek seferde toplu olarak hesaplar.
        """
        df = pd.read_parquet(self.monthly_data_path)
         #Her musterinin sadece en son ay kaydini al
        df = df.sort_values("month").drop_duplicates(subset="user_id", keep="last")
         #Sadece henuz ayrilmamis musterileri tut
        df = df[df["churned"] == 0].copy()

         #Tum aktif musteriler icin risk skorunu ve seviyesini hesapla
        df["risk_score"] = self.pipeline.predict_proba(df[self.features])[:, 1]
        df["risk_level"] = df["risk_score"].apply(self._determine_risk_level)
         #En riskli musteriler en ustte gorunecek sekilde sirala
        df = df.sort_values("risk_score", ascending=False)

        return df
