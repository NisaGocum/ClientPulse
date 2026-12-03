from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QLabel,
    QHBoxLayout,
    QFrame
)

from ml.risk_dashboard import RiskDashboard

from PySide6.QtCore import Qt
from database.sqlite_database_manager import SQLiteDatabaseManager
from PySide6.QtWidgets import QTableWidget, QTableWidgetItem
from PySide6.QtWidgets import QPushButton


class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("ClientPulse - Customer Management")
        self.setMinimumSize(1100, 700)

        self.db = SQLiteDatabaseManager()
        self.db.connect()

        self.init_ui()
        self.load_statistics()
        self.load_customers()

    def init_ui(self):
        # Ana pencere
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(25, 25, 25, 25)
        main_layout.setSpacing(20)

        # Baslik
        title = QLabel("ClientPulse")
        title.setStyleSheet("""
            font-size: 28px;
            font-weight: bold;
            color: #2563EB;
        """)

        subtitle = QLabel("Customer Management Dashboard")
        subtitle.setStyleSheet("""
            font-size: 14px;
            color: #64748B;
        """)

        main_layout.addWidget(title)
        main_layout.addWidget(subtitle)

        #risk panosunu acan buton
        self.risk_button = QPushButton("Risk Dashboard")
        self.risk_button.clicked.connect(self.open_risk_dashboard)
        main_layout.addWidget(self.risk_button)

        # Istatistik kartlari
        stats_layout = QHBoxLayout()

        self.total_customers_card = self.create_stat_card(
            "Total Customers", "0"
        )

        self.active_customers_card = self.create_stat_card(
            "Active Customers", "0"
        )

        self.churned_customers_card = self.create_stat_card(
            "Churned Customers", "0"
        )

        stats_layout.addWidget(self.total_customers_card)
        stats_layout.addWidget(self.active_customers_card)
        stats_layout.addWidget(self.churned_customers_card)

        main_layout.addLayout(stats_layout)

        # Ana icerik alani
        content_frame = QFrame()
        content_frame.setStyleSheet("""
            QFrame {
                background-color: white;
                border: 1px solid #E2E8F0;
                border-radius: 10px;
            }
        """)

        content_layout = QVBoxLayout(content_frame)

        section_title = QLabel("Customer List")
        section_title.setStyleSheet("""
            font-size: 18px;
            font-weight: bold;
            color: #1E293B;
            border: none;
        """)

        content_layout.addWidget(section_title)

        self.customer_table = QTableWidget()

        self.customer_table.setColumnCount(6)
        self.customer_table.setHorizontalHeaderLabels([
            "User ID",
            "Country",
            "Industry",
            "Plan",
            "Monthly Price",
            "Status"
        ])

        self.customer_table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )

        self.customer_table.setSelectionBehavior(
            QTableWidget.SelectionBehavior.SelectRows
        )

        self.customer_table.setSelectionMode(
            QTableWidget.SelectionMode.SingleSelection
        )

        content_layout.addWidget(self.customer_table)

        self.customer_table.cellClicked.connect(
            self.show_customer_profile
        )

        # Musteri profil ozeti
        self.profile_frame = QFrame()
        self.profile_frame.setStyleSheet("""
            QFrame {
                background-color: #F8FAFC;
                border: 1px solid #E2E8F0;
                border-radius: 10px;
            }
        """)

        profile_layout = QVBoxLayout(self.profile_frame)

        self.profile_title = QLabel("Customer Profile")
        self.profile_title.setStyleSheet("""
            font-size: 18px;
            font-weight: bold;
            color: #1E293B;
            border: none;
        """)

        self.profile_info = QLabel(
            "Select a customer to view their profile."
        )
        self.profile_info.setStyleSheet("""
            font-size: 13px;
            color: #475569;
            border: none;
        """)

        profile_layout.addWidget(self.profile_title)
        profile_layout.addWidget(self.profile_info)

        self.close_profile_button = QPushButton("Close Profile")
        self.close_profile_button.clicked.connect(
            self.close_customer_profile
        )

        profile_layout.addWidget(self.close_profile_button)

        content_layout.addWidget(self.profile_frame)

        main_layout.addWidget(content_frame)

    def create_stat_card(self, title, value):
        card = QFrame()
        card.setStyleSheet("""
            QFrame {
                background-color: #F8FAFC;
                border: 1px solid #E2E8F0;
                border-radius: 10px;
            }
        """)

        layout = QVBoxLayout(card)

        title_label = QLabel(title)
        title_label.setStyleSheet("""
            color: #64748B;
            font-size: 13px;
            border: none;
        """)

        value_label = QLabel(value)
        value_label.setObjectName("stat_value")
        value_label.setStyleSheet("""
            color: #1E293B;
            font-size: 24px;
            font-weight: bold;
            border: none;
        """)

        layout.addWidget(title_label)
        layout.addWidget(value_label)

        return card

    def load_statistics(self):
        statistics = self.db.get_customer_statistics()

        self.total_customers_card.findChild(
            QLabel, "stat_value"
        ).setText(str(statistics["total_customers"]))

        self.active_customers_card.findChild(
            QLabel, "stat_value"
        ).setText(str(statistics["active_customers"]))

        self.churned_customers_card.findChild(
            QLabel, "stat_value"
        ).setText(str(statistics["churned_customers"]))

    def load_customers(self):
        customers = self.db.get_all_customers()

        self.customer_table.setRowCount(len(customers))

        for row_index, customer in enumerate(customers):
            values = [
                customer["user_id"],
                customer["country"],
                customer["industry"],
                customer["plan_type"],
                f"${customer['monthly_price']:.2f}",
                "Churned" if customer["churned"] else "Active"
            ]

            for column_index, value in enumerate(values):
                item = QTableWidgetItem(str(value))
                self.customer_table.setItem(
                    row_index,
                    column_index,
                    item
                )
    def show_customer_profile(self, row, column):
        self.profile_frame.show()
        user_id = self.customer_table.item(row, 0).text()

        customer = self.db.connection.execute(
            """
            SELECT *
            FROM customer_profiles
            WHERE user_id = ?
            """,
            (user_id,)
        ).fetchone()

        if customer is None:
            return

        self.profile_title.setText(
            f"Customer Profile - {customer['user_id']}"
        )

        profile_text = (
            f"Country: {customer['country']}\n"
            f"Industry: {customer['industry']}\n"
            f"Company Size: {customer['company_size']}\n"
            f"Plan: {customer['plan_type']}\n"
            f"Monthly Price: ${customer['monthly_price']:.2f}\n"
            f"Billing Period: {customer['billing_period']}\n"
            f"Total Revenue: ${customer['total_revenue']:.2f}\n"
            f"Feature Usage Score: {customer['feature_usage_score']}\n"
            f"Support Tickets: {customer['support_tickets']}\n"
            f"Payment Failures: {customer['payment_failures']}\n"
            f"Status: {'Churned' if customer['churned'] else 'Active'}"
        )

        self.profile_info.setText(profile_text)

    def closeEvent(self, event):
        self.db.disconnect()
        event.accept()

    def close_customer_profile(self):
        self.profile_frame.hide()

        # Risk panosunu ayri pencerede acma
    def open_risk_dashboard(self):
        dashboard = RiskDashboard(self)
        dashboard.exec()