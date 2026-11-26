from unittest.mock import Mock, patch

from ml.schemas.command_schema import ActuatorCommand
from mqtt.command_publisher import MQTTCommandPublisher


def test_command_publisher():

    command = ActuatorCommand(
        action="FAN_ON",
        source="SAFETY_RULE",
        risk="HIGH",
        safe=False,
        reason="High temperature detected.",
        device="FAN",
    )

    publisher = MQTTCommandPublisher()

    publisher.mqtt.client.publish = Mock(
        return_value=Mock(rc=0)
    )

    result = publisher.publish(
        command
    )

    assert result["action"] == "FAN_ON"
    assert result["source"] == "SAFETY_RULE"
    assert result["risk"] == "HIGH"
    assert result["safe"] is False