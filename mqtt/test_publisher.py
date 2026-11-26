import time

from mqtt.client import MQTTClient
from mqtt.publisher import MQTTPublisher


def main():

    mqtt_client = MQTTClient()

    publisher = MQTTPublisher(
        mqtt_client
    )

    try:

        mqtt_client.connect()

        time.sleep(2)

        sensor_data = {
            "temperature": 31.5,
            "humidity": 76.0,
            "motion": True,
            "light": 350,
            "gas": 1100,
            "current": 0.8,
            "power": 180.0,
        }

        publisher.publish_sensor_data(
            sensor_data
        )

        time.sleep(2)

    except Exception as error:

        print(
            f"Publisher test failed: {error}"
        )

    finally:

        mqtt_client.disconnect()


if __name__ == "__main__":
    main()