import pandas as pd
import joblib
from pathlib import Path

from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QLabel,
    QTableWidget, QTableWidgetItem,
    QHBoxLayout
)

from PySide6.QtGui import QColor
 #Ortak tahmin servisini iceri aktariyoruz.
from services.risk_prediction_service import RiskPredictionService


# Projenin ana klasorunu belirleme
ROOT = Path(__file__).resolve().parents[2]


class RiskDashboard(QDialog):

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setWindowTitle("ClientPulse - Risk Dashboard")
        self.resize(1000, 650)

        self.layout = QVBoxLayout(self)
        self.prediction_service = RiskPredictionService() #Servis örneği

        self.load_risks()

    def load_risks(self):
         #Modeli burada tekrar yüklemek yerine ortak servis üzerinden tek kaynaklı skorları alıyoruz
        df = self.prediction_service.predict_all_active_dashboard()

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