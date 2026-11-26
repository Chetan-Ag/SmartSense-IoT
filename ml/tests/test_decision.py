from ml.decision.safety_rules import SafetyRules
from ml.decision.actuator_decision import ActuatorDecision
from ml.schemas.prediction_schema import AIPrediction


# ============================================================
# SAFETY RULE TESTS
# ============================================================

def test_normal_environment():

    sensor_data = {
        "temperature": 25.0,
        "humidity": 60.0,
        "gas": 500,
        "current": 0.5,
        "power": 100.0,
        "motion": False,
    }

    result = SafetyRules.evaluate(sensor_data)

    assert result["safe"] is True
    assert result["risk"] == "LOW"
    assert result["level"] == "NORMAL"
    assert result["actions"] == []
    assert result["issues"] == []


def test_high_temperature():

    sensor_data = {
        "temperature": 37.0,
        "humidity": 60.0,
        "gas": 500,
        "current": 0.5,
        "power": 100.0,
        "motion": False,
    }

    result = SafetyRules.evaluate(sensor_data)

    assert result["safe"] is False
    assert result["risk"] == "HIGH"
    assert result["level"] == "WARNING"

    assert "FAN_ON" in result["actions"]
    assert "HIGH_TEMPERATURE" in result["issues"]


def test_critical_gas():

    sensor_data = {
        "temperature": 25.0,
        "humidity": 60.0,
        "gas": 3500,
        "current": 0.5,
        "power": 100.0,
        "motion": False,
    }

    result = SafetyRules.evaluate(sensor_data)

    assert result["safe"] is False
    assert result["risk"] == "CRITICAL"
    assert result["level"] == "CRITICAL"

    assert "ALERT" in result["actions"]
    assert "CRITICAL_GAS" in result["issues"]


def test_high_current():

    sensor_data = {
        "temperature": 25.0,
        "humidity": 60.0,
        "gas": 500,
        "current": 6.0,
        "power": 500.0,
        "motion": False,
    }

    result = SafetyRules.evaluate(sensor_data)

    assert result["safe"] is False
    assert result["risk"] == "HIGH"
    assert result["level"] == "WARNING"

    assert "ALERT" in result["actions"]
    assert "HIGH_CURRENT" in result["issues"]


def test_critical_power():

    sensor_data = {
        "temperature": 25.0,
        "humidity": 60.0,
        "gas": 500,
        "current": 2.0,
        "power": 1600.0,
        "motion": False,
    }

    result = SafetyRules.evaluate(sensor_data)

    assert result["safe"] is False
    assert result["risk"] == "CRITICAL"
    assert result["level"] == "CRITICAL"

    assert "POWER_CUTOFF" in result["actions"]
    assert "CRITICAL_POWER" in result["issues"]


# ============================================================
# AI + SAFETY DECISION TESTS
# ============================================================

def test_ai_recommendation_used_when_environment_is_safe():

    sensor_data = {
        "temperature": 25.0,
        "humidity": 60.0,
        "gas": 500,
        "current": 0.5,
        "power": 100.0,
        "motion": False,
    }

    prediction = AIPrediction(
        state="WARNING",
        risk="LOW",
        recommendation="FAN_ON",
        reason="Temperature may become uncomfortable.",
        confidence=0.90,
    )

    result = ActuatorDecision.decide(
        sensor_data,
        prediction,
    )

    assert result["action"] == "FAN_ON"
    assert result["source"] == "AI"
    assert result["safe"] is True


def test_safety_overrides_ai():

    sensor_data = {
        "temperature": 25.0,
        "humidity": 60.0,
        "gas": 3500,
        "current": 0.5,
        "power": 100.0,
        "motion": False,
    }

    prediction = AIPrediction(
        state="NORMAL",
        risk="LOW",
        recommendation="NONE",
        reason="Environment appears normal.",
        confidence=0.95,
    )

    result = ActuatorDecision.decide(
        sensor_data,
        prediction,
    )

    assert result["action"] == "ALERT"
    assert result["source"] == "SAFETY_RULE"
    assert result["risk"] == "CRITICAL"
    assert result["safe"] is False


def test_safety_overrides_wrong_ai_recommendation():

    sensor_data = {
        "temperature": 37.0,
        "humidity": 60.0,
        "gas": 500,
        "current": 0.5,
        "power": 100.0,
        "motion": False,
    }

    prediction = AIPrediction(
        state="NORMAL",
        risk="LOW",
        recommendation="LIGHT_ON",
        reason="Turn on the light.",
        confidence=0.80,
    )

    result = ActuatorDecision.decide(
        sensor_data,
        prediction,
    )

    assert result["action"] == "FAN_ON"
    assert result["source"] == "SAFETY_RULE"
    assert result["risk"] == "HIGH"
    assert result["safe"] is False


def test_no_action_when_everything_is_normal():

    sensor_data = {
        "temperature": 25.0,
        "humidity": 60.0,
        "gas": 500,
        "current": 0.5,
        "power": 100.0,
        "motion": False,
    }

    prediction = AIPrediction(
        state="NORMAL",
        risk="LOW",
        recommendation="NONE",
        reason="Environment is normal.",
        confidence=0.95,
    )

    result = ActuatorDecision.decide(
        sensor_data,
        prediction,
    )

    assert result["action"] == "NONE"
    assert result["source"] == "NONE"
    assert result["risk"] == "LOW"
    assert result["safe"] is True


# ============================================================
# NEW SAFETY API TESTS
# ============================================================

def test_normal_safety():

    sensor_data = {
        "temperature": 25.0,
        "humidity": 60.0,
        "motion": False,
        "light": 1000,
        "gas": 500,
        "current": 0.5,
        "power": 100.0,
    }

    result = SafetyRules.evaluate(sensor_data)

    assert result["level"] == "NORMAL"
    assert result["risk"] == "LOW"
    assert result["safe"] is True
    assert result["issues"] == []
    assert result["actions"] == []


def test_high_temperature_safety():

    sensor_data = {
        "temperature": 37.0,
        "humidity": 60.0,
        "motion": False,
        "light": 1000,
        "gas": 500,
        "current": 0.5,
        "power": 100.0,
    }

    result = SafetyRules.evaluate(sensor_data)

    assert result["level"] == "WARNING"
    assert result["risk"] == "HIGH"

    # HIGH temperature is considered unsafe
    # because the safety layer must activate the fan.
    assert result["safe"] is False

    assert "HIGH_TEMPERATURE" in result["issues"]
    assert "FAN_ON" in result["actions"]


def test_critical_gas_safety():

    sensor_data = {
        "temperature": 25.0,
        "humidity": 60.0,
        "motion": False,
        "light": 1000,
        "gas": 3000,
        "current": 0.5,
        "power": 100.0,
    }

    result = SafetyRules.evaluate(sensor_data)

    assert result["level"] == "CRITICAL"
    assert result["risk"] == "CRITICAL"
    assert result["safe"] is False

    assert "CRITICAL_GAS" in result["issues"]
    assert "ALERT" in result["actions"]


def test_critical_power_safety():

    sensor_data = {
        "temperature": 25.0,
        "humidity": 60.0,
        "motion": False,
        "light": 1000,
        "gas": 500,
        "current": 0.5,
        "power": 700.0,
    }

    result = SafetyRules.evaluate(sensor_data)

    assert result["level"] == "CRITICAL"
    assert result["risk"] == "CRITICAL"
    assert result["safe"] is False

    assert "CRITICAL_POWER" in result["issues"]
    assert "POWER_CUTOFF" in result["actions"]