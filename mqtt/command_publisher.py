import json

from mqtt.client import MQTTClient
from config.settings import MQTT_COMMAND_TOPIC


class MQTTCommandPublisher:
    """
    Publishes actuator commands to the ESP32
    through the SmartSense MQTT command topic.
    """

    def __init__(self, mqtt_client=None):
        """
        Use an existing MQTTClient when supplied.

        This allows SmartSenseBackend to reuse the
        same MQTT connection for sensor subscriptions
        and actuator commands.
        """

        self.mqtt = (
            mqtt_client
            if mqtt_client is not None
            else MQTTClient()
        )

    def publish(self, command):
        """
        Publish an ActuatorCommand to MQTT.
        """

        payload = command.to_json_dict()

        message = json.dumps(
            payload,
            separators=(",", ":"),
        )

        result = self.mqtt.client.publish(
            MQTT_COMMAND_TOPIC,
            message,
            qos=1,
        )

        if result.rc != 0:
            raise RuntimeError(
                f"MQTT command publish failed. "
                f"Return code: {result.rc}"
            )

        print(
            f"Published actuator command "
            f"to '{MQTT_COMMAND_TOPIC}'"
        )

        print(message)

        return payload

    def connect(self):
        """
        Connect the underlying MQTT client.
        """

        self.mqtt.connect()

    def disconnect(self):
        """
        Disconnect the underlying MQTT client.
        """

        self.mqtt.disconnect()