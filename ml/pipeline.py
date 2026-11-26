from typing import Any

from ml.schemas.sensor_schema import SensorData
from ml.models.hf_model import HuggingFaceModel
from ml.inference.response_parser import ResponseParser
from ml.decision.actuator_decision import ActuatorDecision


class MLPipeline:
    """
    Complete SmartSense AI pipeline.

    Sensor data
        ↓
    Validation / schema
        ↓
    Hugging Face AI
        ↓
    Response parser
        ↓
    Safety rules
        ↓
    Actuator decision
    """

    def __init__(self):

        self.ai_model = HuggingFaceModel()
        self.response_parser = ResponseParser()

    def process(
        self,
        sensor_data: dict[str, Any],
    ) -> dict[str, Any]:

        # ---------------------------------------------
        # 1. Validate sensor data
        # ---------------------------------------------

        sensor = SensorData(
            temperature=float(
                sensor_data["temperature"]
            ),
            humidity=float(
                sensor_data["humidity"]
            ),
            motion=bool(
                sensor_data["motion"]
            ),
            light=float(
                sensor_data["light"]
            ),
            gas=float(
                sensor_data["gas"]
            ),
            current=float(
                sensor_data["current"]
            ),
            power=float(
                sensor_data["power"]
            ),
        )

        validated_data = sensor.to_dict()

        # ---------------------------------------------
        # 2. Send sensor data to AI
        # ---------------------------------------------

        raw_ai_response = self.ai_model.analyze(
            validated_data
        )

        # ---------------------------------------------
        # 3. Parse AI response
        # ---------------------------------------------

        prediction = self.response_parser.parse(
            raw_ai_response
        )

        # ---------------------------------------------
        # 4. Apply safety rules + final decision
        # ---------------------------------------------

        decision = ActuatorDecision.decide(
            validated_data,
            prediction,
        )

        # ---------------------------------------------
        # 5. Return complete result
        # ---------------------------------------------

        return {
            "sensor_data": validated_data,
            "ai_prediction": prediction.to_dict(),
            "decision": decision,
        }