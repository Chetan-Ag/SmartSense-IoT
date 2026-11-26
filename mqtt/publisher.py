import json
from typing import Any

from mqtt.client import MQTTClient
from config.settings import MQTT_SENSOR_TOPIC


class MQTTPublisher:

    def __init__(self, mqtt_client: MQTTClient):
        self.mqtt_client = mqtt_client

    def publish_sensor_data(
        self,
        sensor_data: dict[str, Any],
    ) -> None:

        payload = json.dumps(sensor_data)

        result = self.mqtt_client.client.publish(
            MQTT_SENSOR_TOPIC,
            payload,
            qos=1,
        )

        if result.rc == 0:
            print(
                f"Published sensor data to "
                f"'{MQTT_SENSOR_TOPIC}'"
            )
            print(payload)
        else:
            print(
                f"MQTT publish failed. "
                f"Return code: {result.rc}"
            )