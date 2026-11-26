import time

from mqtt.client import MQTTClient


def main():

    mqtt_client = MQTTClient()

    try:

        mqtt_client.connect()

        print(
            "Waiting for MQTT connection..."
        )

        time.sleep(5)

        print(
            "MQTT connection test finished."
        )

    except Exception as error:

        print(
            f"MQTT connection failed: {error}"
        )

    finally:

        mqtt_client.disconnect()


if __name__ == "__main__":
    main()