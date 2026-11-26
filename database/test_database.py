from database.database import (
    initialize_database,
    save_sensor_data,
    save_ai_prediction,
    save_decision,
    save_event,
    get_latest_sensor,
    get_latest_ai_prediction,
    get_latest_decision,
    get_recent_events,
)


def test_database():

    initialize_database()

    sensor_data = {
        "temperature": 25.5,
        "humidity": 60.0,
        "motion": False,
        "light": 1000,
        "gas": 500,
        "current": 0.5,
        "power": 115.0,
    }

    sensor_id = save_sensor_data(
        sensor_data
    )

    assert sensor_id is not None
    assert sensor_id > 0

    latest_sensor = get_latest_sensor()

    assert latest_sensor is not None
    assert latest_sensor["temperature"] == 25.5
    assert latest_sensor["humidity"] == 60.0
    assert latest_sensor["motion"] == 0
    assert latest_sensor["gas"] == 500


def test_ai_prediction():

    prediction = {
        "state": "NORMAL",
        "risk": "LOW",
        "recommendation": "NONE",
        "reason": "Environment is normal.",
        "confidence": 0.95,
    }

    prediction_id = save_ai_prediction(
        prediction
    )

    assert prediction_id > 0

    latest = get_latest_ai_prediction()

    assert latest is not None
    assert latest["state"] == "NORMAL"
    assert latest["risk"] == "LOW"


def test_decision():

    decision = {
        "action": "NONE",
        "source": "NONE",
        "risk": "LOW",
        "safe": True,
        "reason": "Environment is normal.",
    }

    decision_id = save_decision(
        decision
    )

    assert decision_id > 0

    latest = get_latest_decision()

    assert latest is not None
    assert latest["action"] == "NONE"
    assert latest["safe"] == 1


def test_event():

    event_id = save_event(
        event_type="SYSTEM",
        severity="INFO",
        message="SmartSense test event",
        action=None,
        source="TEST",
    )

    assert event_id > 0

    events = get_recent_events(
        limit=10
    )

    assert len(events) > 0
    assert events[0]["event_type"] == "SYSTEM"


if __name__ == "__main__":
    initialize_database()

    print()
    print("========================================")
    print("       DATABASE TEST")
    print("========================================")

    test_database()
    test_ai_prediction()
    test_decision()
    test_event()

    print()
    print("Database tests passed.")