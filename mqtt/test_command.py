from ml.schemas.command_schema import ActuatorCommand
from mqtt.command_publisher import MQTTCommandPublisher


def main():

    print()
    print("========================================")
    print("   SMARTSENSE COMMAND TEST")
    print("========================================")

    command = ActuatorCommand(
        action="FAN_ON",
        source="SAFETY_RULE",
        risk="HIGH",
        safe=False,
        reason="High temperature detected.",
        device="FAN",
    )

    publisher = MQTTCommandPublisher()

    try:

        print()
        print("Connecting to MQTT...")

        publisher.connect()

        print()
        print("Sending test command...")

        publisher.publish(command)

        print()
        print("Command sent successfully.")

    except Exception as e:

        print()
        print(
            f"Command test failed: {e}"
        )

    finally:

        publisher.disconnect()

        print()
        print("MQTT command test finished.")


if __name__ == "__main__":
    main()