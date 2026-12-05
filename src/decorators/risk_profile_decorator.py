from typing import Any, Dict, List
from models.customer_profile import CustomerProfile


class RiskProfileDecorator:
    """
    Decorator Tasarim Deseni ile yazilmis bir siniftir. Bu sinif, yazılan CustomerProfile sinifini bozmadan onu sarar.
    Calisma aninda bu musteri profiline:
    - Risk skoru ve risk duzeyi
    - Ekranda gorunecek risk etiketleri ("Düşük kullanım" vb.)
    - Aksiyon/Bildirim modulu kodlarini ekler.
    """

    def __init__(self, customer_profile: CustomerProfile, prediction_result: Dict[str, Any]):
         # Orijinal musteri profilini iceride sakliyoruz
        self._profile = customer_profile
         # RiskPredictionService'ten gelen tahmin ve aciklama sonuclarini sakliyoruz
        self._prediction = prediction_result

    def __getattr__(self, name: str) -> Any:
        """
        Eger disaridan bu nesneye orijinal profildeki bir alan sorulursa,
        otomatik olarak icerideki asil CustomerProfile nesnesinden alip verir.
        """
        return getattr(self._profile, name)

    @property
    def wrapped_profile(self) -> CustomerProfile:
         #Iceride sarili duran saf CustomerProfile nesnesini dondurur.
        return self._profile

    @property
    def risk_score(self) -> float:
         #Musterinin 0 ile 1 arasindaki ayrilma risk skorunu dondurur.
        return self._prediction["risk_score"]

    @property
    def risk_level(self) -> str:
         #Risk seviyesini ('High', 'Medium' veya 'Low') dondurur.
        return self._prediction["risk_level"]

    @property
    def is_high_risk(self) -> bool:
         #Musterinin kritik esigi asip asmadigini (True/False) dondurur.
        return self._prediction["is_high_risk"]

    @property
    def risk_labels(self) -> List[str]:
         #Arayuzde gosterilecek okunabilir etiket listesini dondurur. Ornek: ['Düşük kullanım']
        return self._prediction["risk_labels"]

    @property
    def reason_codes(self) -> List[str]:
         #4. arkadasimizin Strategy/Observer modulu icin standart etken kodlarini dondurur. Ornek: ['LOW_USAGE']
        return self._prediction["reason_codes"]

    @property
    def top_factors(self) -> List[Dict[str, Any]]:
         #Riski artiran en etkili etkenlerin detayli aciklama listesini dondurur.
        return self._prediction["top_factors"]

    def get_risk_summary(self) -> Dict[str, Any]:
         #Hem musteri bilgilerini hem de risk analizini tek bir sozlukte birlestirip verir.
        return {
            "user_id": self._profile.user_id,
            "plan_type": self._profile.plan_type,
            "monthly_price": self._profile.monthly_price,
            "risk_score": self.risk_score,
            "risk_level": self.risk_level,
            "risk_labels": self.risk_labels,
            "reason_codes": self.reason_codes,
            "top_factors": self.top_factors,
        }