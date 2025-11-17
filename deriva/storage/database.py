"""
Database Storage

SQLite database for storing activity logs, drift history, and configuration.
"""

import logging
from datetime import datetime
from pathlib import Path
from typing import List, Optional, Dict
from dataclasses import dataclass, asdict
import sqlite3
import json

logger = logging.getLogger(__name__)


@dataclass
class ActivityLog:
    """Represents a logged activity."""
    id: Optional[int] = None
    timestamp: Optional[datetime] = None
    platform: str = ""
    query: str = ""
    concept: str = ""
    action: str = ""  # "search", "watch", "click", "scroll"
    details: Optional[Dict] = None
    success: bool = True

    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.now()
        if self.details is None:
            self.details = {}


class Database:
    """
    SQLite database manager for Deriva.

    Stores activity logs, drift history, and statistics.
    """

    def __init__(self, db_path: Path = Path("data/deriva.db")):
        """
        Initialize database.

        Args:
            db_path: Path to SQLite database file
        """
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)

        self.conn: Optional[sqlite3.Connection] = None

        logger.info(f"Initialized Database: {db_path}")

    def connect(self) -> None:
        """Connect to database."""
        self.conn = sqlite3.connect(str(self.db_path))
        self.conn.row_factory = sqlite3.Row  # Enable column access by name
        logger.debug("Database connected")

    def disconnect(self) -> None:
        """Disconnect from database."""
        if self.conn:
            self.conn.close()
            self.conn = None
            logger.debug("Database disconnected")

    def __enter__(self):
        """Context manager entry."""
        self.connect()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.disconnect()

    def initialize_schema(self) -> None:
        """Create database tables if they don't exist."""
        logger.info("Initializing database schema...")

        cursor = self.conn.cursor()

        # Activity logs table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS activity_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                platform TEXT NOT NULL,
                query TEXT,
                concept TEXT,
                action TEXT NOT NULL,
                details TEXT,
                success BOOLEAN DEFAULT TRUE
            )
        """)

        # Drift sessions table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS drift_sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                seed_concepts TEXT,
                drifted_concepts TEXT,
                chaos_level REAL,
                drift_distance TEXT,
                num_queries INTEGER,
                duration_seconds INTEGER,
                success BOOLEAN DEFAULT TRUE
            )
        """)

        # Concepts cache table (for tracking interestingness, etc.)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS concepts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT UNIQUE NOT NULL,
                qid TEXT,
                interestingness REAL,
                first_seen DATETIME DEFAULT CURRENT_TIMESTAMP,
                last_used DATETIME,
                use_count INTEGER DEFAULT 0
            )
        """)

        # Statistics table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS statistics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date DATE DEFAULT CURRENT_DATE,
                platform TEXT,
                queries_executed INTEGER DEFAULT 0,
                videos_watched INTEGER DEFAULT 0,
                total_watch_time INTEGER DEFAULT 0,
                errors INTEGER DEFAULT 0
            )
        """)

        self.conn.commit()
        logger.info("Database schema initialized")

    def log_activity(self, activity: ActivityLog) -> int:
        """
        Log an activity.

        Args:
            activity: ActivityLog object

        Returns:
            ID of inserted row
        """
        cursor = self.conn.cursor()

        cursor.execute("""
            INSERT INTO activity_logs (timestamp, platform, query, concept, action, details, success)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            activity.timestamp,
            activity.platform,
            activity.query,
            activity.concept,
            activity.action,
            json.dumps(activity.details) if activity.details else None,
            activity.success,
        ))

        self.conn.commit()

        return cursor.lastrowid

    def get_recent_activities(self, limit: int = 50, platform: Optional[str] = None) -> List[ActivityLog]:
        """
        Get recent activities.

        Args:
            limit: Maximum number of activities to return
            platform: Filter by platform (optional)

        Returns:
            List of ActivityLog objects
        """
        cursor = self.conn.cursor()

        if platform:
            cursor.execute("""
                SELECT * FROM activity_logs
                WHERE platform = ?
                ORDER BY timestamp DESC
                LIMIT ?
            """, (platform, limit))
        else:
            cursor.execute("""
                SELECT * FROM activity_logs
                ORDER BY timestamp DESC
                LIMIT ?
            """, (limit,))

        rows = cursor.fetchall()

        activities = []
        for row in rows:
            activities.append(ActivityLog(
                id=row["id"],
                timestamp=datetime.fromisoformat(row["timestamp"]),
                platform=row["platform"],
                query=row["query"],
                concept=row["concept"],
                action=row["action"],
                details=json.loads(row["details"]) if row["details"] else {},
                success=bool(row["success"]),
            ))

        return activities

    def log_drift_session(
        self,
        seed_concepts: List[str],
        drifted_concepts: List[str],
        chaos_level: float,
        drift_distance: tuple,
        num_queries: int,
        duration_seconds: int,
        success: bool = True,
    ) -> int:
        """
        Log a complete drift session.

        Args:
            seed_concepts: Initial seed concepts
            drifted_concepts: Generated drift concepts
            chaos_level: Chaos level used
            drift_distance: Distance range used
            num_queries: Number of queries generated
            duration_seconds: Session duration
            success: Whether session succeeded

        Returns:
            ID of inserted row
        """
        cursor = self.conn.cursor()

        cursor.execute("""
            INSERT INTO drift_sessions (
                seed_concepts, drifted_concepts, chaos_level, drift_distance,
                num_queries, duration_seconds, success
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            json.dumps(seed_concepts),
            json.dumps(drifted_concepts),
            chaos_level,
            json.dumps(drift_distance),
            num_queries,
            duration_seconds,
            success,
        ))

        self.conn.commit()

        return cursor.lastrowid

    def update_concept(self, title: str, qid: Optional[str] = None, interestingness: Optional[float] = None) -> None:
        """
        Update or insert concept metadata.

        Args:
            title: Concept title
            qid: Wikidata QID
            interestingness: Interestingness score
        """
        cursor = self.conn.cursor()

        # Check if exists
        cursor.execute("SELECT id, use_count FROM concepts WHERE title = ?", (title,))
        row = cursor.fetchone()

        if row:
            # Update
            use_count = row["use_count"] + 1

            cursor.execute("""
                UPDATE concepts
                SET qid = COALESCE(?, qid),
                    interestingness = COALESCE(?, interestingness),
                    last_used = CURRENT_TIMESTAMP,
                    use_count = ?
                WHERE title = ?
            """, (qid, interestingness, use_count, title))

        else:
            # Insert
            cursor.execute("""
                INSERT INTO concepts (title, qid, interestingness, last_used, use_count)
                VALUES (?, ?, ?, CURRENT_TIMESTAMP, 1)
            """, (title, qid, interestingness))

        self.conn.commit()

    def get_statistics(self, days: int = 7) -> Dict:
        """
        Get statistics for the last N days.

        Args:
            days: Number of days to look back

        Returns:
            Dictionary with statistics
        """
        cursor = self.conn.cursor()

        cursor.execute("""
            SELECT
                COUNT(*) as total_activities,
                SUM(CASE WHEN success = 1 THEN 1 ELSE 0 END) as successful_activities,
                COUNT(DISTINCT DATE(timestamp)) as active_days,
                COUNT(DISTINCT platform) as platforms_used,
                COUNT(DISTINCT concept) as unique_concepts
            FROM activity_logs
            WHERE timestamp >= datetime('now', '-' || ? || ' days')
        """, (days,))

        row = cursor.fetchone()

        return dict(row) if row else {}

    def export_to_csv(self, output_path: Path, days: Optional[int] = None) -> None:
        """
        Export activity logs to CSV.

        Args:
            output_path: Path to output CSV file
            days: Number of days to export (None = all)
        """
        import csv

        cursor = self.conn.cursor()

        if days:
            cursor.execute("""
                SELECT * FROM activity_logs
                WHERE timestamp >= datetime('now', '-' || ? || ' days')
                ORDER BY timestamp DESC
            """, (days,))
        else:
            cursor.execute("SELECT * FROM activity_logs ORDER BY timestamp DESC")

        rows = cursor.fetchall()

        with open(output_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)

            # Header
            writer.writerow(["ID", "Timestamp", "Platform", "Query", "Concept", "Action", "Details", "Success"])

            # Data
            for row in rows:
                writer.writerow([
                    row["id"],
                    row["timestamp"],
                    row["platform"],
                    row["query"],
                    row["concept"],
                    row["action"],
                    row["details"],
                    "Success" if row["success"] else "Failed",
                ])

        logger.info(f"Exported {len(rows)} activities to {output_path}")
