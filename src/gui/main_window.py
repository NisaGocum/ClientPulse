from datetime import date

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QCheckBox,
    QDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)


from database.sqlite_database_manager import SQLiteDatabaseManager
from decorators.risk_profile_decorator import RiskProfileDecorator
from ml.risk_dashboard import RiskDashboard
from models.customer_profile import CustomerProfile
from services.action_recommendation_service import ActionRecommendationService
from services.notifications.risk_alert_publisher import RiskAlertPublisher
from services.notifications.sqlite_notification_observer import SQLiteNotificationObserver
from services.risk_prediction_service import RiskPredictionService


class NotificationsDialog(QDialog):
    """Okunmamış ve geçmiş risk bildirimlerini yönetmeye yarayan pencere."""

    def __init__(self, observer: SQLiteNotificationObserver, parent=None):
        super().__init__(parent)
        self.observer = observer
        self.setWindowTitle("Risk Notifications")
        self.setMinimumSize(700, 420)

        layout = QVBoxLayout(self)

        # Üst filtre satırı
        filter_row = QHBoxLayout()
        self.only_unread_checkbox = QCheckBox("Only Unread")
        self.only_unread_checkbox.stateChanged.connect(self.refresh_list)
        filter_row.addWidget(self.only_unread_checkbox)
        filter_row.addStretch()
        layout.addLayout(filter_row)

        # Bildirim listesi
        self.list_widget = QListWidget()
        layout.addWidget(self.list_widget)

        # Alt işlem butonları
        btn_row = QHBoxLayout()

        self.mark_read_btn = QPushButton("Mark Selected as Read")
        self.mark_read_btn.clicked.connect(self.mark_selected_as_read)

        self.mark_all_read_btn = QPushButton("Mark All as Read")
        self.mark_all_read_btn.clicked.connect(self.mark_all_as_read)

        self.clear_read_btn = QPushButton("Clear Read")
        self.clear_read_btn.clicked.connect(self.clear_read)

        self.close_btn = QPushButton("Close")
        self.close_btn.clicked.connect(self.accept)

        btn_row.addWidget(self.mark_read_btn)
        btn_row.addWidget(self.mark_all_read_btn)
        btn_row.addWidget(self.clear_read_btn)
        btn_row.addStretch()
        btn_row.addWidget(self.close_btn)
        layout.addLayout(btn_row)

        self.refresh_list()

    def _sync_parent_badge(self) -> None:
        if self.parent() is not None and hasattr(self.parent(), "refresh_notification_badge"):
            self.parent().refresh_notification_badge()

    def refresh_list(self) -> None:
        self.list_widget.clear()
        only_unread = self.only_unread_checkbox.isChecked()
        notifications = self.observer.get_notifications(only_unread=only_unread)

        if not notifications:
            msg = (
                "No unread notifications."
                if only_unread
                else "No notifications recorded yet."
            )
            empty_item = QListWidgetItem(msg)
            empty_item.setFlags(Qt.ItemFlag.NoItemFlags)
            self.list_widget.addItem(empty_item)
            return

        for n in notifications:
            status_tag = "[UNREAD]" if int(n["is_read"]) == 0 else "[READ]"
            text = (
                f"{status_tag} [{n['target_team']}] {n['message']} "
                f"({n['created_at']})"
            )
            item = QListWidgetItem(text)
            item.setData(Qt.ItemDataRole.UserRole, int(n["id"]))
            self.list_widget.addItem(item)

    def mark_selected_as_read(self) -> None:
        current_item = self.list_widget.currentItem()
        if current_item is None:
            return

        notif_id = current_item.data(Qt.ItemDataRole.UserRole)
        if notif_id is not None:
            self.observer.mark_as_read(int(notif_id))
            self.refresh_list()
            self._sync_parent_badge()

    def mark_all_as_read(self) -> None:
        self.observer.mark_all_as_read()
        self.refresh_list()
        self._sync_parent_badge()

    def clear_read(self) -> None:
        self.observer.clear_read()
        self.refresh_list()
        self._sync_parent_badge()

class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("ClientPulse - Customer Management")
        self.setMinimumSize(1100, 700)

        self.db = SQLiteDatabaseManager()
        self.db.connect()
        self.prediction_service = RiskPredictionService()

        # Aşama 1 & Aşama 2 servisleri
        self.recommendation_service = ActionRecommendationService()
        self.notification_observer = SQLiteNotificationObserver(self.db)
        self.alert_publisher = RiskAlertPublisher(self.notification_observer)

        self.init_ui()
        self.load_statistics()
        self.load_customers()
        self.refresh_notification_badge()

    def init_ui(self):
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

        # Ust aksiyon butonlari (Risk Dashboard + Bildirimler)
        top_actions_layout = QHBoxLayout()

        self.risk_button = QPushButton("Risk Dashboard")
        self.risk_button.clicked.connect(self.open_risk_dashboard)

        self.notifications_button = QPushButton("Notifications (0)")
        self.notifications_button.clicked.connect(self.open_notifications_dialog)

        top_actions_layout.addWidget(self.risk_button)
        top_actions_layout.addWidget(self.notifications_button)
        top_actions_layout.addStretch()

        main_layout.addLayout(top_actions_layout)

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

        self.risk_info = QLabel(
            "Select a customer to view risk analysis."
        )
        self.risk_info.setWordWrap(True)
        self.risk_info.setStyleSheet("""
            font-size: 13px;
            color: #1E293B;
            border: none;
        """)

        self.actions_info = QLabel(
            "Recommended actions will appear here."
        )
        self.actions_info.setWordWrap(True)
        self.actions_info.setStyleSheet("""
            font-size: 13px;
            color: #0F172A;
            border: none;
        """)

        profile_layout.addWidget(self.profile_title)

        details_row = QHBoxLayout()
        details_row.addWidget(self.profile_info)
        details_row.addWidget(self.risk_info)
        details_row.addWidget(self.actions_info)
        profile_layout.addLayout(details_row)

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

        profile_obj = CustomerProfile(
            user_id=customer["user_id"],
            signup_date=date.fromisoformat(customer["signup_date"]),
            country=customer["country"],
            company_size=int(customer["company_size"]),
            industry=customer["industry"],
            plan_type=customer["plan_type"],
            monthly_price=float(customer["monthly_price"]),
            billing_period=customer["billing_period"],
            seats_purchased=int(customer["seats_purchased"]),
            discount_pct=float(customer["discount_pct"]),
            payment_method=customer["payment_method"],
            total_revenue=float(customer["total_revenue"]),
            ltv_12m=float(customer["ltv_12m"]),
            sessions_per_month=int(customer["sessions_per_month"]),
            feature_usage_score=float(customer["feature_usage_score"]),
            support_tickets=int(customer["support_tickets"]),
            payment_failures=int(customer["payment_failures"]),
            last_active_date=date.fromisoformat(customer["last_active_date"]),
            churned=bool(customer["churned"]),
            churn_date=date.fromisoformat(customer["churn_date"]) if customer["churn_date"] else None,
            tenure_months=int(customer["tenure_months"]),
            acquisition_channel=customer["acquisition_channel"],
        )

        prediction = self.prediction_service.predict_for_user(user_id, profile=profile_obj)
        decorated_profile = RiskProfileDecorator(profile_obj, prediction)

        labels_text = ", ".join(decorated_profile.risk_labels) if decorated_profile.risk_labels else "None"
        codes_text = ", ".join(decorated_profile.reason_codes)
        factors_text = "\n".join(
            f"- {f['explanation']} (Contribution: {f['contribution']:+.2f})"
            for f in decorated_profile.top_factors
        )

        self.risk_info.setText(
            f"Risk Score: {decorated_profile.risk_score:.3f}\n"
            f"Risk Level: {decorated_profile.risk_level}\n"
            f"Risk Labels: {labels_text}\n"
            f"Reason Codes: {codes_text}\n"
            f"Top Risk Factors:\n{factors_text}"
        )

        # Aksiyon önerilerini üret ve arayüzde göster
        actions = self.recommendation_service.get_recommendations(decorated_profile)
        if actions:
            actions_lines = [
                f"- [{a.priority}] {a.title} ({a.target_team})\n  {a.description}"
                for a in actions
            ]
            self.actions_info.setText("Recommended Actions:\n" + "\n".join(actions_lines))
        else:
            self.actions_info.setText("Recommended Actions:\nNo specific retention action required.")

        # Yüksek risk durumunda tekrar kontrolü yaparak bildirim üret ve sayacı güncelle
        created = self.alert_publisher.evaluate_and_notify(decorated_profile, actions)
        if created:
            self.refresh_notification_badge()

    def refresh_notification_badge(self):
        unread_count = self.notification_observer.get_unread_count()
        self.notifications_button.setText(f"Notifications ({unread_count})")

    def open_notifications_dialog(self):
        dialog = NotificationsDialog(self.notification_observer, self)
        dialog.exec()
        self.refresh_notification_badge()

    def closeEvent(self, event):
        self.db.disconnect()
        event.accept()

    def close_customer_profile(self):
        self.profile_frame.hide()

    def open_risk_dashboard(self):
        dashboard = RiskDashboard(self)
        dashboard.exec()