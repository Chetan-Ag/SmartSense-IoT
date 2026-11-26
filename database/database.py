import sqlite3
from pathlib import Path
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional


# ============================================================
# SMARTSENSE DATABASE
# SQLite storage for sensor data, AI results and events
# ============================================================


# Database location:
# E:\Projects\EP\data\smartsense.db

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
DATABASE_PATH = DATA_DIR / "smartsense.db"


# ============================================================
# Database Connection
# ============================================================

def get_connection() -> sqlite3.Connection:
    """
    Create and return a SQLite database connection.
    """

    DATA_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    connection = sqlite3.connect(
        DATABASE_PATH
    )

    connection.row_factory = sqlite3.Row

    return connection


# ============================================================
# Initialize Database
# ============================================================

def initialize_database() -> None:
    """
    Create all SmartSense database tables if they do not exist.
    """

    connection = get_connection()

    cursor = connection.cursor()

    # --------------------------------------------------------
    # Sensor readings
    # --------------------------------------------------------

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS sensor_readings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,

            timestamp TEXT NOT NULL,

            temperature REAL,
            humidity REAL,
            motion INTEGER,

            light REAL,
            gas REAL,

            current REAL,
            power REAL
        )
        """
    )

    # --------------------------------------------------------
    # AI predictions
    # --------------------------------------------------------

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS ai_predictions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,

            timestamp TEXT NOT NULL,

            state TEXT,
            risk TEXT,
            recommendation TEXT,
            reason TEXT,
            confidence REAL
        )
        """
    )

    # --------------------------------------------------------
    # Final decisions / actuator actions
    # --------------------------------------------------------

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS decisions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,

            timestamp TEXT NOT NULL,

            action TEXT,
            source TEXT,
            risk TEXT,
            safe INTEGER,
            reason TEXT
        )
        """
    )

    # --------------------------------------------------------
    # System events
    # --------------------------------------------------------

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,

            timestamp TEXT NOT NULL,

            event_type TEXT NOT NULL,
            severity TEXT,

            message TEXT,

            action TEXT,
            source TEXT
        )
        """
    )

    connection.commit()

    connection.close()


# ============================================================
# Timestamp
# ============================================================

def current_timestamp() -> str:
    """
    Return the current UTC timestamp.
    """

    return datetime.now(
        timezone.utc
    ).isoformat()


# ============================================================
# Save Sensor Data
# ============================================================

def save_sensor_data(
    sensor_data: Dict[str, Any]
) -> int:
    """
    Store one sensor reading.

    Returns:
        Database row ID.
    """

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute(
        """
        INSERT INTO sensor_readings (
            timestamp,
            temperature,
            humidity,
            motion,
            light,
            gas,
            current,
            power
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            current_timestamp(),

            sensor_data.get(
                "temperature"
            ),

            sensor_data.get(
                "humidity"
            ),

            int(
                bool(
                    sensor_data.get(
                        "motion",
                        False
                    )
                )
            ),

            sensor_data.get(
                "light"
            ),

            sensor_data.get(
                "gas"
            ),

            sensor_data.get(
                "current"
            ),

            sensor_data.get(
                "power"
            )
        )
    )

    row_id = cursor.lastrowid

    connection.commit()

    connection.close()

    return row_id


# ============================================================
# Save AI Prediction
# ============================================================

def save_ai_prediction(
    prediction: Dict[str, Any]
) -> int:
    """
    Store one AI prediction.

    Returns:
        Database row ID.
    """

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute(
        """
        INSERT INTO ai_predictions (
            timestamp,
            state,
            risk,
            recommendation,
            reason,
            confidence
        )
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            current_timestamp(),

            prediction.get(
                "state"
            ),

            prediction.get(
                "risk"
            ),

            prediction.get(
                "recommendation"
            ),

            prediction.get(
                "reason"
            ),

            prediction.get(
                "confidence"
            )
        )
    )

    row_id = cursor.lastrowid

    connection.commit()

    connection.close()

    return row_id


# ============================================================
# Save Final Decision
# ============================================================

def save_decision(
    decision: Dict[str, Any]
) -> int:
    """
    Store one final actuator decision.

    Returns:
        Database row ID.
    """

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute(
        """
        INSERT INTO decisions (
            timestamp,
            action,
            source,
            risk,
            safe,
            reason
        )
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            current_timestamp(),

            decision.get(
                "action"
            ),

            decision.get(
                "source"
            ),

            decision.get(
                "risk"
            ),

            int(
                bool(
                    decision.get(
                        "safe",
                        False
                    )
                )
            ),

            decision.get(
                "reason"
            )
        )
    )

    row_id = cursor.lastrowid

    connection.commit()

    connection.close()

    return row_id


# ============================================================
# Save Event
# ============================================================

def save_event(
    event_type: str,
    severity: str,
    message: str,
    action: Optional[str] = None,
    source: Optional[str] = None
) -> int:
    """
    Store a system event.
    """

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute(
        """
        INSERT INTO events (
            timestamp,
            event_type,
            severity,
            message,
            action,
            source
        )
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            current_timestamp(),

            event_type,

            severity,

            message,

            action,

            source
        )
    )

    row_id = cursor.lastrowid

    connection.commit()

    connection.close()

    return row_id


# ============================================================
# Get Latest Sensor Reading
# ============================================================

def get_latest_sensor() -> Optional[Dict[str, Any]]:
    """
    Return the most recent sensor reading.
    """

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT *
        FROM sensor_readings
        ORDER BY id DESC
        LIMIT 1
        """
    )

    row = cursor.fetchone()

    connection.close()

    if row is None:
        return None

    return dict(row)


# ============================================================
# Get Sensor History
# ============================================================

def get_sensor_history(
    limit: int = 100
) -> List[Dict[str, Any]]:
    """
    Return recent sensor readings.
    """

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT *
        FROM sensor_readings
        ORDER BY id DESC
        LIMIT ?
        """,
        (
            limit,
        )
    )

    rows = cursor.fetchall()

    connection.close()

    return [
        dict(row)
        for row in rows
    ]


# ============================================================
# Get Latest AI Prediction
# ============================================================

def get_latest_ai_prediction() -> Optional[Dict[str, Any]]:
    """
    Return the latest AI prediction.
    """

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT *
        FROM ai_predictions
        ORDER BY id DESC
        LIMIT 1
        """
    )

    row = cursor.fetchone()

    connection.close()

    if row is None:
        return None

    return dict(row)


# ============================================================
# Get Latest Decision
# ============================================================

def get_latest_decision() -> Optional[Dict[str, Any]]:
    """
    Return the latest actuator decision.
    """

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT *
        FROM decisions
        ORDER BY id DESC
        LIMIT 1
        """
    )

    row = cursor.fetchone()

    connection.close()

    if row is None:
        return None

    return dict(row)


# ============================================================
# Get Recent Events
# ============================================================

def get_recent_events(
    limit: int = 50
) -> List[Dict[str, Any]]:
    """
    Return recent system events.
    """

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT *
        FROM events
        ORDER BY id DESC
        LIMIT ?
        """,
        (
            limit,
        )
    )

    rows = cursor.fetchall()

    connection.close()

    return [
        dict(row)
        for row in rows
    ]


# ============================================================
# Main
# ============================================================

if __name__ == "__main__":

    print()
    print("========================================")
    print("       SMARTSENSE DATABASE")
    print("========================================")

    initialize_database()

    print()
    print("Database initialized successfully.")

    print(
        f"Database location: {DATABASE_PATH}"
    )

    print()