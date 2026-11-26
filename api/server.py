"""
SmartSense FastAPI Backend

Run from the project root:
    python -m api.server

Features:
- SQLite sensor-history storage
- REST API for dashboard
- Deterministic safety engine
- Local AI-style fallback analysis
- Optional MQTT/ESP32 sensor ingestion
- Demo sensor mode
- Persistent dashboard history
"""

from __future__ import annotations

import json
import os
import random
import sqlite3
import threading
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field


# ============================================================
# OPTIONAL MQTT
# ============================================================

try:
    import paho.mqtt.client as mqtt
except ImportError:
    mqtt = None


# ============================================================
# CONFIGURATION
# ============================================================

ROOT = Path(__file__).resolve().parent.parent

DB_PATH = Path(
    os.getenv(
        "SMARTSENSE_DB",
        ROOT / "smartsense.db"
    )
)

MQTT_HOST = os.getenv("SMARTSENSE_MQTT_HOST", "")
MQTT_PORT = int(
    os.getenv("SMARTSENSE_MQTT_PORT", "8883")
)

MQTT_USERNAME = os.getenv(
    "SMARTSENSE_MQTT_USERNAME",
    ""
)

MQTT_PASSWORD = os.getenv(
    "SMARTSENSE_MQTT_PASSWORD",
    ""
)

SENSOR_TOPIC = os.getenv(
    "SMARTSENSE_SENSOR_TOPIC",
    "smartsense/sensors"
)

COMMAND_TOPIC = os.getenv(
    "SMARTSENSE_COMMAND_TOPIC",
    "smartsense/commands"
)

DEMO_MODE = (
    os.getenv(
        "SMARTSENSE_DEMO_MODE",
        "true"
    ).lower()
    == "true"
)


# ============================================================
# FASTAPI APPLICATION
# ============================================================

app = FastAPI(
    title="SmartSense API",
    version="1.0.0",
    description=(
        "Smart room monitoring, "
        "AI analysis and safety decision API."
    ),
)


# ============================================================
# CORS
# ============================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================================
# SENSOR MODEL
# ============================================================

class SensorPayload(BaseModel):
    temperature: float = Field(default=25.0)
    humidity: float = Field(default=60.0)
    motion: bool | int = Field(default=False)
    light: float = Field(default=500.0)
    gas: float = Field(default=500.0)
    current: float = Field(default=0.5)
    power: float = Field(default=100.0)
    timestamp: str | None = None


# ============================================================
# GLOBAL STATE
# ============================================================

state_lock = threading.Lock()

latest_sensor: dict[str, Any] | None = None
latest_ai: dict[str, Any] | None = None
latest_decision: dict[str, Any] | None = None


# ============================================================
# TIME
# ============================================================

def utc_now() -> str:
    """Return the current UTC timestamp."""
    return datetime.now(timezone.utc).isoformat()


# ============================================================
# DATABASE
# ============================================================

def db():
    """Create a SQLite database connection."""
    connection = sqlite3.connect(
        DB_PATH,
        check_same_thread=False
    )
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    """Create all required database tables."""

    with db() as con:

        # ----------------------------------------------------
        # SENSOR DATA
        # ----------------------------------------------------

        con.execute(
            """
            CREATE TABLE IF NOT EXISTS sensor_data (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                temperature REAL NOT NULL,
                humidity REAL NOT NULL,
                motion INTEGER NOT NULL,
                light REAL NOT NULL,
                gas REAL NOT NULL,
                current REAL NOT NULL,
                power REAL NOT NULL,
                timestamp TEXT NOT NULL
            )
            """
        )

        # ----------------------------------------------------
        # AI PREDICTIONS
        # ----------------------------------------------------

        con.execute(
            """
            CREATE TABLE IF NOT EXISTS ai_predictions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                state TEXT NOT NULL,
                risk TEXT NOT NULL,
                recommendation TEXT NOT NULL,
                reason TEXT NOT NULL,
                confidence REAL,
                timestamp TEXT NOT NULL
            )
            """
        )

        # ----------------------------------------------------
        # FINAL DECISIONS
        # ----------------------------------------------------

        con.execute(
            """
            CREATE TABLE IF NOT EXISTS decisions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                action TEXT NOT NULL,
                source TEXT NOT NULL,
                risk TEXT NOT NULL,
                safe INTEGER NOT NULL,
                reason TEXT NOT NULL,
                timestamp TEXT NOT NULL
            )
            """
        )

        # ----------------------------------------------------
        # EVENTS
        # ----------------------------------------------------

        con.execute(
            """
            CREATE TABLE IF NOT EXISTS events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                event_type TEXT NOT NULL,
                severity TEXT NOT NULL,
                message TEXT NOT NULL,
                timestamp TEXT NOT NULL
            )
            """
        )

        con.commit()


# ============================================================
# SENSOR NORMALIZATION
# ============================================================

def normalize_sensor(
    payload: SensorPayload | dict[str, Any]
) -> dict[str, Any]:
    """
    Convert incoming sensor data into a consistent format.
    """

    if isinstance(payload, SensorPayload):
        data = payload.model_dump()
    else:
        data = dict(payload)

    timestamp = (
        data.get("timestamp")
        or utc_now()
    )

    motion_value = data.get(
        "motion",
        False
    )

    motion = (
        motion_value is True
        or motion_value == 1
        or motion_value == "1"
        or str(motion_value).lower() == "true"
    )

    return {
        "temperature": float(
            data.get("temperature", 25.0)
        ),
        "humidity": float(
            data.get("humidity", 60.0)
        ),
        "motion": motion,
        "light": float(
            data.get("light", 500.0)
        ),
        "gas": float(
            data.get("gas", 500.0)
        ),
        "current": float(
            data.get("current", 0.5)
        ),
        "power": float(
            data.get("power", 100.0)
        ),
        "timestamp": timestamp,
    }


# ============================================================
# SAVE SENSOR
# ============================================================

def save_sensor(sensor: dict[str, Any]):
    """Save a sensor reading into SQLite."""

    with db() as con:

        con.execute(
            """
            INSERT INTO sensor_data
            (
                temperature,
                humidity,
                motion,
                light,
                gas,
                current,
                power,
                timestamp
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                sensor["temperature"],
                sensor["humidity"],
                1 if sensor["motion"] else 0,
                sensor["light"],
                sensor["gas"],
                sensor["current"],
                sensor["power"],
                sensor["timestamp"],
            ),
        )

        con.commit()


# ============================================================
# SAFETY ENGINE
# ============================================================

def safety_rules(
    sensor: dict[str, Any]
) -> dict[str, Any]:
    """
    Deterministic safety rules.

    Priority:

    CRITICAL
        gas >= 3000
        power >= 700

    HIGH
        current >= 6

    WARNING
        temperature >= 35

    Temperature warning remains SAFE because
    it is considered a comfort condition.
    """

    temperature = sensor["temperature"]
    gas = sensor["gas"]
    current = sensor["current"]
    power = sensor["power"]

    # --------------------------------------------------------
    # CRITICAL GAS
    # --------------------------------------------------------

    if gas >= 3000:

        return {
            "safe": False,
            "risk": "CRITICAL",
            "action": "ALERT",
            "source": "SAFETY_OVERRIDE",
            "reason": (
                "Gas level above critical threshold."
            ),
            "rule": "GAS_CRITICAL",
        }

    # --------------------------------------------------------
    # CRITICAL POWER
    # --------------------------------------------------------

    if power >= 700:

        return {
            "safe": False,
            "risk": "CRITICAL",
            "action": "POWER_CUTOFF",
            "source": "SAFETY_OVERRIDE",
            "reason": (
                "Power consumption above "
                "critical threshold."
            ),
            "rule": "POWER_CRITICAL",
        }

    # --------------------------------------------------------
    # HIGH CURRENT
    # --------------------------------------------------------

    if current >= 6:

        return {
            "safe": False,
            "risk": "HIGH",
            "action": "POWER_LIMIT",
            "source": "SAFETY_OVERRIDE",
            "reason": (
                "Current above high-risk threshold."
            ),
            "rule": "CURRENT_HIGH",
        }

    # --------------------------------------------------------
    # TEMPERATURE WARNING
    # --------------------------------------------------------

    if temperature >= 35:

        return {
            "safe": True,
            "risk": "WARNING",
            "action": "FAN_ON",
            "source": "SAFETY_RULE",
            "reason": (
                "Temperature above comfort threshold; "
                "cooling is recommended."
            ),
            "rule": "TEMPERATURE_WARNING",
        }

    # --------------------------------------------------------
    # NORMAL
    # --------------------------------------------------------

    return {
        "safe": True,
        "risk": "LOW",
        "action": "NONE",
        "source": "AI",
        "reason": (
            "All conditions normal. "
            "No action required."
        ),
        "rule": "NONE",
    }


# ============================================================
# LOCAL AI FALLBACK
# ============================================================

def local_ai(
    sensor: dict[str, Any]
) -> dict[str, Any]:
    """
    Local deterministic AI-style fallback.

    This keeps the dashboard functional even when
    an external AI service is unavailable.
    """

    temperature = sensor["temperature"]
    humidity = sensor["humidity"]
    gas = sensor["gas"]
    power = sensor["power"]

    # --------------------------------------------------------
    # CRITICAL GAS
    # --------------------------------------------------------

    if gas >= 3000:

        state = "CRITICAL"
        risk = "CRITICAL"
        recommendation = "ALERT"

        reason = (
            "Gas level indicates a critical "
            "environmental condition."
        )

        confidence = 0.99

    # --------------------------------------------------------
    # CRITICAL POWER
    # --------------------------------------------------------

    elif power >= 700:

        state = "UNSAFE"
        risk = "CRITICAL"
        recommendation = "POWER_CUTOFF"

        reason = (
            "Electrical power is above "
            "the critical safety threshold."
        )

        confidence = 0.99

    # --------------------------------------------------------
    # HIGH TEMPERATURE
    # --------------------------------------------------------

    elif temperature >= 35:

        state = "WARM"
        risk = "MEDIUM"
        recommendation = "FAN_ON"

        reason = (
            "Temperature is above the "
            "preferred comfort range."
        )

        confidence = 0.94

    # --------------------------------------------------------
    # HIGH HUMIDITY
    # --------------------------------------------------------

    elif humidity >= 80:

        state = "HUMID"
        risk = "MEDIUM"
        recommendation = "FAN_ON"

        reason = (
            "Humidity is elevated and "
            "ventilation is recommended."
        )

        confidence = 0.91

    # --------------------------------------------------------
    # NORMAL
    # --------------------------------------------------------

    else:

        state = "NORMAL"
        risk = "LOW"
        recommendation = "NONE"

        reason = (
            "Environmental conditions appear normal."
        )

        confidence = 0.96

    return {
        "state": state,
        "risk": risk,
        "recommendation": recommendation,
        "reason": reason,
        "confidence": confidence,
        "timestamp": utc_now(),
    }


# ============================================================
# FINAL DECISION ENGINE
# ============================================================

def final_decision(
    sensor: dict[str, Any],
    ai: dict[str, Any]
) -> dict[str, Any]:

    safety = safety_rules(sensor)

    # --------------------------------------------------------
    # SAFETY OVERRIDES AI
    # --------------------------------------------------------

    if not safety["safe"]:

        return {
            "safe": False,
            "risk": safety["risk"],
            "action": safety["action"],
            "source": safety["source"],
            "reason": safety["reason"],
            "rule": safety["rule"],
            "timestamp": utc_now(),
        }

    # --------------------------------------------------------
    # SAFETY WARNING
    # --------------------------------------------------------

    if safety["action"] != "NONE":

        return {
            "safe": True,
            "risk": safety["risk"],
            "action": safety["action"],
            "source": safety["source"],
            "reason": safety["reason"],
            "rule": safety["rule"],
            "timestamp": utc_now(),
        }

    # --------------------------------------------------------
    # AI RECOMMENDATION
    # --------------------------------------------------------

    recommendation = (
        ai.get("recommendation")
        or "NONE"
    )

    return {
        "safe": True,
        "risk": ai.get("risk", "LOW"),
        "action": recommendation,
        "source": "AI",
        "reason": ai.get(
            "reason",
            "No action required."
        ),
        "rule": (
            "AI_RECOMMENDATION"
            if recommendation != "NONE"
            else "NONE"
        ),
        "timestamp": utc_now(),
    }


# ============================================================
# SAVE AI RESULT
# ============================================================

def save_ai(ai: dict[str, Any]):

    with db() as con:

        con.execute(
            """
            INSERT INTO ai_predictions
            (
                state,
                risk,
                recommendation,
                reason,
                confidence,
                timestamp
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                ai["state"],
                ai["risk"],
                ai["recommendation"],
                ai["reason"],
                ai.get("confidence"),
                ai["timestamp"],
            ),
        )

        con.commit()


# ============================================================
# SAVE FINAL DECISION
# ============================================================

def save_decision(
    decision: dict[str, Any]
):

    with db() as con:

        con.execute(
            """
            INSERT INTO decisions
            (
                action,
                source,
                risk,
                safe,
                reason,
                timestamp
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                decision["action"],
                decision["source"],
                decision["risk"],
                1 if decision["safe"] else 0,
                decision["reason"],
                decision["timestamp"],
            ),
        )

        con.commit()


# ============================================================
# SAVE EVENT
# ============================================================

def save_event(
    event_type: str,
    severity: str,
    message: str
):

    with db() as con:

        con.execute(
            """
            INSERT INTO events
            (
                event_type,
                severity,
                message,
                timestamp
            )
            VALUES (?, ?, ?, ?)
            """,
            (
                event_type,
                severity,
                message,
                utc_now(),
            ),
        )

        con.commit()


# ============================================================
# PROCESS SENSOR DATA
# ============================================================

def process_sensor(
    sensor: dict[str, Any]
):

    global latest_sensor
    global latest_ai
    global latest_decision

    sensor = normalize_sensor(sensor)

    ai = local_ai(sensor)

    decision = final_decision(
        sensor,
        ai
    )

    # Save everything
    save_sensor(sensor)
    save_ai(ai)
    save_decision(decision)

    # Save event for any action
    if decision["action"] != "NONE":

        if decision["risk"] == "CRITICAL":
            severity = "CRITICAL"
        elif decision["risk"] in (
            "HIGH",
            "WARNING",
            "MEDIUM"
        ):
            severity = "HIGH"
        else:
            severity = "INFO"

        save_event(
            decision["action"],
            severity,
            decision["reason"],
        )

    # Update live state
    with state_lock:

        latest_sensor = sensor
        latest_ai = ai
        latest_decision = decision


# ============================================================
# LOAD LATEST DATA FROM DATABASE
# ============================================================

def load_latest_from_db():

    global latest_sensor
    global latest_ai
    global latest_decision

    with db() as con:

        # ----------------------------------------------------
        # SENSOR
        # ----------------------------------------------------

        row = con.execute(
            """
            SELECT *
            FROM sensor_data
            ORDER BY id DESC
            LIMIT 1
            """
        ).fetchone()

        if row:

            latest_sensor = {
                "temperature": row["temperature"],
                "humidity": row["humidity"],
                "motion": bool(row["motion"]),
                "light": row["light"],
                "gas": row["gas"],
                "current": row["current"],
                "power": row["power"],
                "timestamp": row["timestamp"],
            }

        # ----------------------------------------------------
        # AI
        # ----------------------------------------------------

        row = con.execute(
            """
            SELECT *
            FROM ai_predictions
            ORDER BY id DESC
            LIMIT 1
            """
        ).fetchone()

        if row:

            latest_ai = {
                "state": row["state"],
                "risk": row["risk"],
                "recommendation": row[
                    "recommendation"
                ],
                "reason": row["reason"],
                "confidence": row["confidence"],
                "timestamp": row["timestamp"],
            }

        # ----------------------------------------------------
        # DECISION
        # ----------------------------------------------------

        row = con.execute(
            """
            SELECT *
            FROM decisions
            ORDER BY id DESC
            LIMIT 1
            """
        ).fetchone()

        if row:

            latest_decision = {
                "action": row["action"],
                "source": row["source"],
                "risk": row["risk"],
                "safe": bool(row["safe"]),
                "reason": row["reason"],
                "timestamp": row["timestamp"],
            }


# ============================================================
# DEMO SENSOR
# ============================================================

def demo_sensor():

    base = {
        "temperature": 31.5,
        "humidity": 76.0,
        "motion": True,
        "light": 350,
        "gas": 1100,
        "current": 0.8,
        "power": 180.0,
    }

    return {
        **base,

        "temperature": round(
            base["temperature"]
            + random.uniform(-0.3, 0.3),
            1,
        ),

        "humidity": round(
            base["humidity"]
            + random.uniform(-0.8, 0.8),
            1,
        ),

        "light": max(
            0,
            round(
                base["light"]
                + random.uniform(-20, 20)
            ),
        ),

        "gas": max(
            0,
            round(
                base["gas"]
                + random.uniform(-60, 60)
            ),
        ),

        "current": round(
            max(
                0,
                base["current"]
                + random.uniform(-0.05, 0.05),
            ),
            2,
        ),

        "power": round(
            max(
                0,
                base["power"]
                + random.uniform(-12, 12),
            ),
            1,
        ),

        "timestamp": utc_now(),
    }


# ============================================================
# DEMO LOOP
# ============================================================

def demo_loop():

    while True:

        try:

            process_sensor(
                demo_sensor()
            )

        except Exception as exc:

            print(
                "Demo loop error:",
                exc
            )

        time.sleep(5)


# ============================================================
# MQTT
# ============================================================

def mqtt_on_connect(
    client,
    userdata,
    flags,
    rc,
    properties=None
):

    if rc == 0:

        print(
            "MQTT connected. "
            f"Subscribing to {SENSOR_TOPIC}"
        )

        client.subscribe(
            SENSOR_TOPIC
        )

    else:

        print(
            "MQTT connection failed:",
            rc
        )


def mqtt_on_message(
    client,
    userdata,
    msg
):

    try:

        payload = json.loads(
            msg.payload.decode("utf-8")
        )

        process_sensor(payload)

    except Exception as exc:

        print(
            "MQTT message error:",
            exc
        )


def start_mqtt():

    if not mqtt or not MQTT_HOST:

        print(
            "MQTT not configured."
        )

        return

    try:

        client = mqtt.Client(
            mqtt.CallbackAPIVersion.VERSION2
        )

        if MQTT_USERNAME:

            client.username_pw_set(
                MQTT_USERNAME,
                MQTT_PASSWORD
            )

        client.tls_set()

        client.on_connect = mqtt_on_connect
        client.on_message = mqtt_on_message

        def loop():

            try:

                client.connect(
                    MQTT_HOST,
                    MQTT_PORT,
                    keepalive=60
                )

                client.loop_forever()

            except Exception as exc:

                print(
                    "MQTT disabled/unavailable:",
                    exc
                )

        threading.Thread(
            target=loop,
            daemon=True
        ).start()

    except Exception as exc:

        print(
            "MQTT initialization error:",
            exc
        )


# ============================================================
# STARTUP
# ============================================================

@app.on_event("startup")
def startup():

    init_db()

    load_latest_from_db()

    # --------------------------------------------------------
    # Create initial demo data if database is empty
    # --------------------------------------------------------

    if (
        latest_sensor is None
        and DEMO_MODE
    ):

        process_sensor(
            {
                "temperature": 31.5,
                "humidity": 76.0,
                "motion": True,
                "light": 350,
                "gas": 1100,
                "current": 0.8,
                "power": 180.0,
            }
        )

    # --------------------------------------------------------
    # MQTT
    # --------------------------------------------------------

    if MQTT_HOST:

        start_mqtt()

    # --------------------------------------------------------
    # DEMO MODE
    # --------------------------------------------------------

    elif DEMO_MODE:

        threading.Thread(
            target=demo_loop,
            daemon=True
        ).start()


# ============================================================
# ROOT
# ============================================================

@app.get("/")
def root():

    return {
        "name": "SmartSense API",
        "status": "online",
        "version": "1.0.0",
        "endpoints": [
            "/api/status",
            "/api/sensors/latest",
            "/api/sensors/history",
            "/api/ai/latest",
            "/api/decision/latest",
            "/api/events",
            "/api/dashboard",
        ],
    }


# ============================================================
# STATUS
# ============================================================

@app.get("/api/status")
def status():

    return {
        "status": "online",
        "timestamp": utc_now(),
    }


# ============================================================
# LATEST SENSOR
# ============================================================

@app.get("/api/sensors/latest")
def sensors_latest():

    if latest_sensor is None:

        raise HTTPException(
            status_code=404,
            detail="No sensor data available",
        )

    return latest_sensor


# ============================================================
# SENSOR HISTORY
# ============================================================

@app.get("/api/sensors/history")
def sensors_history(
    limit: int = 20
):

    limit = max(
        1,
        min(limit, 200)
    )

    with db() as con:

        rows = con.execute(
            """
            SELECT
                temperature,
                humidity,
                motion,
                light,
                gas,
                current,
                power,
                timestamp
            FROM sensor_data
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()

    data = []

    for row in rows:

        data.append(
            {
                "temperature": row[
                    "temperature"
                ],
                "humidity": row[
                    "humidity"
                ],
                "motion": bool(
                    row["motion"]
                ),
                "light": row["light"],
                "gas": row["gas"],
                "current": row[
                    "current"
                ],
                "power": row["power"],
                "timestamp": row[
                    "timestamp"
                ],
            }
        )

    return {
        "data": data
    }


# ============================================================
# LATEST AI RESULT
# ============================================================

@app.get("/api/ai/latest")
def ai_latest():

    if latest_ai is None:

        raise HTTPException(
            status_code=404,
            detail="No AI result available",
        )

    return latest_ai


# ============================================================
# LATEST DECISION
# ============================================================

@app.get("/api/decision/latest")
def decision_latest():

    if latest_decision is None:

        raise HTTPException(
            status_code=404,
            detail="No decision available",
        )

    return latest_decision


# ============================================================
# EVENTS
# ============================================================

@app.get("/api/events")
def events(
    limit: int = 20
):

    limit = max(
        1,
        min(limit, 200)
    )

    with db() as con:

        rows = con.execute(
            """
            SELECT
                event_type,
                severity,
                message,
                timestamp
            FROM events
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()

    return {
        "data": [
            {
                "event_type": row[
                    "event_type"
                ],
                "severity": row[
                    "severity"
                ],
                "message": row[
                    "message"
                ],
                "timestamp": row[
                    "timestamp"
                ],
            }
            for row in rows
        ]
    }


# ============================================================
# DASHBOARD API
# ============================================================

@app.get("/api/dashboard")
def dashboard():

    if latest_sensor is None:

        raise HTTPException(
            status_code=503,
            detail="Waiting for sensor data",
        )

    with db() as con:

        rows = con.execute(
            """
            SELECT
                event_type,
                severity,
                message,
                timestamp
            FROM events
            ORDER BY id DESC
            LIMIT 10
            """
        ).fetchall()

    event_data = [
        {
            "event_type": row[
                "event_type"
            ],
            "severity": row[
                "severity"
            ],
            "message": row[
                "message"
            ],
            "timestamp": row[
                "timestamp"
            ],
        }
        for row in rows
    ]

    return {
        "sensor": latest_sensor,
        "ai": latest_ai,
        "decision": latest_decision,
        "events": event_data,
        "timestamp": utc_now(),
    }


# ============================================================
# SENSOR INGESTION
# ============================================================

@app.post("/api/sensors")
def ingest_sensor(
    payload: SensorPayload
):

    process_sensor(
        payload.model_dump()
    )

    return {
        "status": "accepted",
        "sensor": latest_sensor,
        "ai": latest_ai,
        "decision": latest_decision,
    }


# ============================================================
# RUN SERVER
# ============================================================

if __name__ == "__main__":

    import uvicorn

    uvicorn.run(
        "api.server:app",
        host="127.0.0.1",
        port=8000,
        reload=True,
    )