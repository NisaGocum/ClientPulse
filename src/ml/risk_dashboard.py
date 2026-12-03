import pandas as pd
import joblib
from pathlib import Path

from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QLabel,
    QTableWidget, QTableWidgetItem,
    QHBoxLayout
)

from PySide6.QtGui import QColor


# Projenin ana klasorunu belirleme
ROOT = Path(__file__).resolve().parents[2]


class RiskDashboard(QDialog):

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setWindowTitle("ClientPulse - Risk Dashboard")
        self.resize(1000, 650)

        self.layout = QVBoxLayout(self)

        self.load_risks()

    def load_risks(self):

        # Kaydedilen modeli yukleme
        saved = joblib.load(
            ROOT / "models/churn_model.joblib"
        )

        model = saved["model"]
        features = saved["features"]
        threshold = saved["threshold"]

        # Aylik musteri verilerini okuma
        df = pd.read_parquet(
            ROOT / "data/user_monthly.parquet"
        )

        # Her musterinin en son kaydini alma
        df = df.sort_values("month")
        df = df.drop_duplicates(
            subset="user_id", keep="last"
        )

        # Sadece aktif musterileri secme
        df = df[df["churned"] == 0].copy()

        # Musterilerin risk skorlarini hesaplama
        df["risk_score"] = model.predict_proba(
            df[features]
        )[:, 1]

        # Risk seviyelerini belirleme
        df["risk_level"] = df["risk_score"].apply(
            lambda x: "High" if x >= threshold else "Low"
        )

        # En riskli musterileri basa alma
        df = df.sort_values(
            "risk_score", ascending=False
        )

        # Risk seviyelerine gore musteri sayilari
        high = (df["risk_level"] == "High").sum()
        low = (df["risk_level"] == "Low").sum()

        # Pano basligi
        title = QLabel("Customer Risk Dashboard")
        title.setStyleSheet(
            "font-size: 26px; font-weight: bold;"
            "color: #2563EB;"
        )

        self.layout.addWidget(title)

        # Istatistik kartlari
        stats = QHBoxLayout()

        for text in [
            f"Active Customers: {len(df)}",
            f"High Risk: {high}",
            f"Low Risk: {low}"
        ]:
            label = QLabel(text)
            label.setStyleSheet(
                "font-size: 18px;"
                "font-weight: bold;"
                "padding: 15px;"
                "border: 1px solid #CBD5E1;"
                "border-radius: 10px;"
            )

            stats.addWidget(label)

        self.layout.addLayout(stats)

        # Risk tablosunu olusturma
        table = QTableWidget()

        table.setColumnCount(3)

        table.setHorizontalHeaderLabels([
            "User ID",
            "Risk Score",
            "Risk Level"
        ])

        table.setRowCount(len(df))

        table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )

        # Musterileri tabloya ekleme
        for i, (_, customer) in enumerate(df.iterrows()):

            table.setItem(
                i, 0,
                QTableWidgetItem(str(customer["user_id"]))
            )

            table.setItem(
                i, 1,
                QTableWidgetItem(
                    f"{customer['risk_score']:.3f}"
                )
            )

            risk_item = QTableWidgetItem(
                customer["risk_level"]
            )

            # Risk seviyesine gore renklendirme
            if customer["risk_level"] == "High":
                risk_item.setForeground(QColor("#DC2626"))
            else:
                risk_item.setForeground(QColor("#16A34A"))

            table.setItem(i, 2, risk_item)

        table.horizontalHeader().setStretchLastSection(True)

        self.layout.addWidget(table)