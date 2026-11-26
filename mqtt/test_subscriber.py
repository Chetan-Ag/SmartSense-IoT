import time

from mqtt.client import MQTTClient
from mqtt.subscriber import MQTTSubscriber


def handle_sensor_data(data):

    print(
        "\nSensor data received by Python:"
    )

    print(
        f"Temperature: "
        f"{data.get('temperature')} °C"
    )

    print(
        f"Humidity: "
        f"{data.get('humidity')} %"
    )

    print(
        f"Motion: "
        f"{data.get('motion')}"
    )

    print(
        f"Light: "
        f"{data.get('light')}"
    )

    print(
        f"Gas: "
        f"{data.get('gas')}"
    )

    print(
        f"Current: "
        f"{data.get('current')} A"
    )

    print(
        f"Power: "
        f"{data.get('power')} W"
    )


def main():

    mqtt_client = MQTTClient()

    subscriber = MQTTSubscriber(
        mqtt_client,
        handle_sensor_data,
    )

    try:

        mqtt_client.connect()

        time.sleep(2)

        subscriber.subscribe()

        print(
            "\nWaiting for sensor data..."
        )

        while True:

            time.sleep(1)

    except KeyboardInterrupt:

        print(
            "\nSubscriber stopped."
        )

    except Exception as error:

        print(
            f"Subscriber failed: {error}"
        )

    finally:

        mqtt_client.disconnect()


if __name__ == "__main__":
    main()