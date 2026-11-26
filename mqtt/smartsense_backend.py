import json
import time

from mqtt.client import MQTTClient
from mqtt.publisher import MQTTPublisher
from mqtt.subscriber import MQTTSubscriber
from mqtt.command_publisher import MQTTCommandPublisher

from ml.pipeline import MLPipeline
from ml.decision.command_builder import CommandBuilder

from database.database import (
    initialize_database,
    save_sensor_data,
    save_ai_prediction,
    save_decision,
    save_event,
)

from config.settings import MQTT_AI_TOPIC


class SmartSenseBackend:
    """
    Complete SmartSense backend.

    MQTT sensor data
        ↓
    Database
        ↓
    ML Pipeline
        ↓
    AI + Safety Rules
        ↓
    Final Decision
        ↓
    Command Builder
        ↓
    MQTT Actuator Command
        ↓
    ESP32

    AI is an analysis/recommendation layer.

    The Safety Engine has priority over AI recommendations.
    """

    def __init__(self):

        # ====================================================
        # DATABASE
        # ====================================================

        initialize_database()

        print(
            "SmartSense database initialized."
        )

        # ====================================================
        # MQTT
        # ====================================================

        self.mqtt_client = MQTTClient()

        # Existing AI/result publisher
        self.publisher = MQTTPublisher(
            self.mqtt_client
        )

        # Actuator command publisher
        #
        # IMPORTANT:
        # Reuse the same MQTT client instead of creating
        # another MQTT connection.
        self.command_publisher = MQTTCommandPublisher(
            self.mqtt_client
        )

        # ====================================================
        # ML PIPELINE
        # ====================================================

        self.pipeline = MLPipeline()

        # ====================================================
        # MQTT SUBSCRIBER
        # ====================================================

        self.subscriber = MQTTSubscriber(
            self.mqtt_client,
            self.process_sensor_data,
        )

    # ========================================================
    # PROCESS SENSOR DATA
    # ========================================================

    def process_sensor_data(
        self,
        sensor_data,
    ):

        print(
            "\n"
            "========================================"
        )

        print(
            "        SMARTSENSE AI PROCESSING"
        )

        print(
            "========================================"
        )

        print(
            "\nIncoming sensor data:"
        )

        print(
            json.dumps(
                sensor_data,
                indent=2,
            )
        )

        try:

            # =================================================
            # 1. SAVE SENSOR DATA
            # =================================================

            sensor_id = save_sensor_data(
                sensor_data
            )

            print(
                f"\nSensor data saved to database."
                f" ID: {sensor_id}"
            )

            # =================================================
            # 2. RUN ML PIPELINE
            # =================================================

            result = self.pipeline.process(
                sensor_data
            )

            # =================================================
            # 3. AI PREDICTION
            # =================================================

            ai_prediction = result[
                "ai_prediction"
            ]

            print(
                "\nAI Prediction:"
            )

            print(
                json.dumps(
                    ai_prediction,
                    indent=2,
                )
            )

            # =================================================
            # 4. SAVE AI PREDICTION
            # =================================================

            prediction_id = (
                save_ai_prediction(
                    ai_prediction
                )
            )

            print(
                f"\nAI prediction saved to database."
                f" ID: {prediction_id}"
            )

            # =================================================
            # 5. FINAL SAFETY DECISION
            # =================================================

            decision = result[
                "decision"
            ]

            print(
                "\nFinal Decision:"
            )

            print(
                json.dumps(
                    decision,
                    indent=2,
                )
            )

            # =================================================
            # 6. SAVE DECISION
            # =================================================

            decision_id = save_decision(
                decision
            )

            print(
                f"\nDecision saved to database."
                f" ID: {decision_id}"
            )

            # =================================================
            # 7. BUILD ACTUATOR COMMAND
            # =================================================

            command = CommandBuilder.build(
                decision
            )

            print(
                "\nActuator Command:"
            )

            print(
                json.dumps(
                    command.to_json_dict(),
                    indent=2,
                )
            )

            # =================================================
            # 8. PUBLISH ACTUATOR COMMAND
            # =================================================

            if command.action != "NONE":

                self.command_publisher.publish(
                    command
                )

            else:

                print(
                    "\nNo actuator command required."
                )

            # =================================================
            # 9. SAVE EVENT
            # =================================================

            action = decision.get(
                "action"
            )

            source = decision.get(
                "source"
            )

            risk = decision.get(
                "risk"
            )

            reason = decision.get(
                "reason"
            )

            if action != "NONE":

                save_event(
                    event_type="ACTUATOR_ACTION",
                    severity=risk or "UNKNOWN",
                    message=(
                        reason
                        or
                        "Actuator action generated."
                    ),
                    action=action,
                    source=source,
                )

            elif risk in (
                "HIGH",
                "CRITICAL",
            ):

                save_event(
                    event_type="SAFETY",
                    severity=risk,
                    message=(
                        reason
                        or
                        "Safety condition detected."
                    ),
                    action=action,
                    source=source,
                )

            # =================================================
            # 10. PREPARE MQTT AI RESPONSE
            # =================================================

            response = {
                "sensor_data": result[
                    "sensor_data"
                ],

                "ai_prediction": ai_prediction,

                "decision": decision,
            }

            payload = json.dumps(
                response
            )

            # =================================================
            # 11. PUBLISH AI RESULT
            # =================================================

            mqtt_result = (
                self.mqtt_client.client.publish(
                    MQTT_AI_TOPIC,
                    payload,
                    qos=1,
                )
            )

            if mqtt_result.rc == 0:

                print(
                    f"\nAI result published to "
                    f"'{MQTT_AI_TOPIC}'"
                )

            else:

                print(
                    "\nFailed to publish AI result."
                    f" Return code: "
                    f"{mqtt_result.rc}"
                )

        except Exception as error:

            # =================================================
            # ERROR HANDLING
            # =================================================

            print(
                "\nERROR processing sensor data:"
            )

            print(
                error
            )

            # Save error as a database event

            try:

                save_event(
                    event_type="ERROR",
                    severity="ERROR",
                    message=str(error),
                    action=None,
                    source="BACKEND",
                )

            except Exception as database_error:

                print(
                    "Could not save error event:"
                )

                print(
                    database_error
                )

        print(
            "\n========================================"
        )

    # ========================================================
    # START BACKEND
    # ========================================================

    def start(self):

        print(
            "\n========================================"
        )

        print(
            "       SMARTSENSE BACKEND"
        )

        print(
            "========================================"
        )

        print(
            "\nStarting MQTT connection..."
        )

        # ====================================================
        # CONNECT ONCE
        # ====================================================

        self.mqtt_client.connect()

        time.sleep(1)

        # ====================================================
        # SUBSCRIBE TO SENSOR DATA
        # ====================================================

        self.subscriber.subscribe()

        print(
            "\nSmartSense backend is running."
        )

        print(
            "Database logging: ENABLED"
        )

        print(
            "AI analysis: ENABLED"
        )

        print(
            "Safety engine: ENABLED"
        )

        print(
            "Actuator command publishing: ENABLED"
        )

        print(
            "Waiting for sensor data..."
        )

        print(
            "Press Ctrl+C to stop."
        )

        try:

            while True:

                time.sleep(1)

        except KeyboardInterrupt:

            print(
                "\nStopping SmartSense backend..."
            )

        finally:

            self.mqtt_client.disconnect()

            print(
                "SmartSense backend stopped."
            )


# ============================================================
# MAIN
# ============================================================

def main():

    backend = SmartSenseBackend()

    backend.start()


if __name__ == "__main__":

    main()