from ml.schemas.command_schema import ActuatorCommand
from ml.decision.command_builder import CommandBuilder


def test_fan_command():

    decision = {
        "action": "FAN_ON",
        "source": "SAFETY_RULE",
        "risk": "HIGH",
        "safe": False,
        "reason": (
            "High temperature detected. "
            "Fan should be activated."
        ),
    }

    command = CommandBuilder.build(
        decision
    )

    assert isinstance(
        command,
        ActuatorCommand,
    )

    assert command.action == "FAN_ON"
    assert command.source == "SAFETY_RULE"
    assert command.risk == "HIGH"
    assert command.safe is False
    assert command.device == "FAN"


def test_light_command():

    decision = {
        "action": "LIGHT_ON",
        "source": "AI",
        "risk": "LOW",
        "safe": True,
        "reason": "Motion detected in a dark room.",
    }

    command = CommandBuilder.build(
        decision
    )

    assert command.action == "LIGHT_ON"
    assert command.source == "AI"
    assert command.risk == "LOW"
    assert command.safe is True
    assert command.device == "LIGHT"


def test_power_cutoff_command():

    decision = {
        "action": "POWER_CUTOFF",
        "source": "SAFETY_RULE",
        "risk": "CRITICAL",
        "safe": False,
        "reason": "Critical power consumption detected.",
    }

    command = CommandBuilder.build(
        decision
    )

    assert command.action == "POWER_CUTOFF"
    assert command.source == "SAFETY_RULE"
    assert command.risk == "CRITICAL"
    assert command.safe is False
    assert command.device == "MAIN_POWER"


def test_alert_command():

    decision = {
        "action": "ALERT",
        "source": "SAFETY_RULE",
        "risk": "CRITICAL",
        "safe": False,
        "reason": "Critical gas detected.",
    }

    command = CommandBuilder.build(
        decision
    )

    assert command.action == "ALERT"
    assert command.device == "ALERT"


def test_none_command():

    decision = {
        "action": "NONE",
        "source": "NONE",
        "risk": "LOW",
        "safe": True,
        "reason": "Environment is normal.",
    }

    command = CommandBuilder.build(
        decision
    )

    assert command.action == "NONE"
    assert command.source == "NONE"
    assert command.risk == "LOW"
    assert command.safe is True
    assert command.device is None


def test_invalid_action():

    decision = {
        "action": "DO_SOMETHING_RANDOM",
        "source": "AI",
        "risk": "LOW",
        "safe": True,
        "reason": "Invalid test action.",
    }

    command = CommandBuilder.build(
        decision
    )

    assert command.action == "NONE"
    assert command.source == "SYSTEM"
    assert command.device is None


def test_command_to_dict():

    command = ActuatorCommand(
        action="FAN_ON",
        source="SAFETY_RULE",
        risk="HIGH",
        safe=False,
        reason="High temperature.",
        device="FAN",
    )

    data = command.to_dict()

    assert data["action"] == "FAN_ON"
    assert data["source"] == "SAFETY_RULE"
    assert data["risk"] == "HIGH"
    assert data["safe"] is False
    assert data["reason"] == "High temperature."
    assert data["device"] == "FAN"


def test_command_to_json_dict_without_device():

    command = ActuatorCommand(
        action="NONE",
        source="NONE",
        risk="LOW",
        safe=True,
        reason="Environment is normal.",
    )

    data = command.to_json_dict()

    assert data == {
        "action": "NONE",
        "source": "NONE",
        "risk": "LOW",
        "safe": True,
        "reason": "Environment is normal.",
    }