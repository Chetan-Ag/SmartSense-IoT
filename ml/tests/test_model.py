from ml.models.hf_model import HuggingFaceModel
from ml.inference.response_parser import ResponseParser


def test_huggingface_connection():

    model = HuggingFaceModel()

    sensor_data = {
        "temperature": 31.5,
        "humidity": 76.0,
        "motion": True,
        "light": 350,
        "gas": 1100,
        "current": 0.8,
        "power": 180.0,
    }

    result = model.analyze(sensor_data)

    assert result is not None
    assert len(result) > 0

    print("\nHugging Face response:")
    print(result)


def test_response_parser():

    response = """
    {
        "state": "WARNING",
        "risk": "MEDIUM",
        "recommendation": "FAN_ON",
        "reason": "Temperature is elevated.",
        "confidence": 0.91
    }
    """

    parser = ResponseParser()

    prediction = parser.parse(response)

    assert prediction.state == "WARNING"
    assert prediction.risk == "MEDIUM"
    assert prediction.recommendation == "FAN_ON"
    assert prediction.reason == "Temperature is elevated."
    assert prediction.confidence == 0.91


def test_response_parser_markdown():

    response = """
    ```json
    {
        "state": "CRITICAL",
        "risk": "HIGH",
        "recommendation": "ALERT",
        "reason": "Gas level is dangerously high.",
        "confidence": 0.98
    }
    ```
    """

    parser = ResponseParser()

    prediction = parser.parse(response)

    assert prediction.state == "CRITICAL"
    assert prediction.risk == "HIGH"
    assert prediction.recommendation == "ALERT"


def test_invalid_ai_response():

    response = """
    This is not valid JSON.
    """

    parser = ResponseParser()

    prediction = parser.parse(response)

    assert prediction.state == "NORMAL"
    assert prediction.risk == "LOW"
    assert prediction.recommendation == "NONE"