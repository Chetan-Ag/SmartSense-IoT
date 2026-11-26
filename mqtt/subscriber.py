import json
from typing import Any, Callable

from mqtt.client import MQTTClient
from config.settings import MQTT_SENSOR_TOPIC


class MQTTSubscriber:
    """
    Subscribes to SmartSense sensor data.
    """

    def __init__(
        self,
        mqtt_client: MQTTClient,
        message_handler: Callable[
            [dict[str, Any]],
            None,
        ],
    ):

        self.mqtt_client = mqtt_client
        self.message_handler = message_handler

        self.mqtt_client.client.on_message = (
            self._on_message
        )

    def subscribe(self):

        result, _ = self.mqtt_client.client.subscribe(
            MQTT_SENSOR_TOPIC,
            qos=1,
        )

        if result == 0:

            print(
                f"Subscribed to "
                f"'{MQTT_SENSOR_TOPIC}'"
            )

        else:

            raise RuntimeError(
                f"MQTT subscription failed: {result}"
            )

    def _on_message(
        self,
        client,
        userdata,
        message,
    ):

        try:

            payload = message.payload.decode(
                "utf-8"
            )

            data = json.loads(payload)

            print(
                "\nReceived sensor data:"
            )

            print(
                json.dumps(
                    data,
                    indent=2,
                )
            )

            self.message_handler(data)

        except json.JSONDecodeError as error:

            print(
                f"Invalid JSON received: {error}"
            )

        except Exception as error:

            print(
                f"Error processing MQTT message: "
                f"{error}"
            )