from typing import Any, Dict, List, Tuple

from services.notifications.base_observer import AlertObserver, RiskAlertEvent


class SQLiteNotificationObserver(AlertObserver):
    """Olayları SQLite veritabanındaki notifications tablosuna kaydeder."""

    def __init__(self, db_manager: Any):
        self.db = db_manager
        self._ensure_table()

    def _ensure_table(self) -> None:
        self.db.connection.execute(
            """
            CREATE TABLE IF NOT EXISTS notifications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT NOT NULL,
                risk_score REAL NOT NULL,
                risk_level TEXT NOT NULL,
                reason_codes TEXT NOT NULL,
                target_team TEXT NOT NULL,
                message TEXT NOT NULL,
                is_read INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL
            )
            """
        )
        self.db.connection.commit()

    def has_unread_duplicate(self, user_id: str, reason_codes_key: str) -> bool:
        row = self.db.connection.execute(
            """
            SELECT id FROM notifications
            WHERE user_id = ? AND reason_codes = ? AND is_read = 0
            LIMIT 1
            """,
            (user_id, reason_codes_key),
        ).fetchone()
        return row is not None

    def on_alert(self, event: RiskAlertEvent) -> None:
        codes_str = ",".join(event.reason_codes)
        self.db.connection.execute(
            """
            INSERT INTO notifications (
                user_id, risk_score, risk_level, reason_codes,
                target_team, message, is_read, created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, 0, ?)
            """,
            (
                event.user_id,
                event.risk_score,
                event.risk_level,
                codes_str,
                event.target_team,
                event.message,
                event.created_at,
            ),
        )
        self.db.connection.commit()

    def get_notifications(self, only_unread: bool = False) -> List[Dict[str, Any]]:
        query = "SELECT * FROM notifications"
        params: Tuple[Any, ...] = ()
        if only_unread:
            query += " WHERE is_read = 0"
        query += " ORDER BY id DESC"
        rows = self.db.connection.execute(query, params).fetchall()

        result: List[Dict[str, Any]] = []
        for r in rows:
            if hasattr(r, "keys"):
                result.append(dict(r))
            else:
                result.append(
                    {
                        "id": r[0],
                        "user_id": r[1],
                        "risk_score": r[2],
                        "risk_level": r[3],
                        "reason_codes": r[4],
                        "target_team": r[5],
                        "message": r[6],
                        "is_read": r[7],
                        "created_at": r[8],
                    }
                )
        return result

    def get_unread_count(self) -> int:
        row = self.db.connection.execute(
            "SELECT COUNT(*) FROM notifications WHERE is_read = 0"
        ).fetchone()
        return int(row[0]) if row else 0

    def mark_as_read(self, notification_id: int) -> None:
        self.db.connection.execute(
            "UPDATE notifications SET is_read = 1 WHERE id = ?",
            (notification_id,),
        )
        self.db.connection.commit()

    def mark_all_as_read(self) -> None:
        self.db.connection.execute("UPDATE notifications SET is_read = 1 WHERE is_read = 0")
        self.db.connection.commit()

    def clear_read(self) -> None:
        self.db.connection.execute("DELETE FROM notifications WHERE is_read = 1")
        self.db.connection.commit()