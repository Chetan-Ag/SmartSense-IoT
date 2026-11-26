from ml.schemas.sensor_schema import SensorData
from ml.schemas.prediction_schema import AIPrediction
from ml.preprocessing.sensor_preprocessor import SensorPreprocessor
from ml.preprocessing.feature_engineering import FeatureEngineer

def test_sensor_data():

    sensor = SensorData(
        temperature=25.0,
        humidity=60.0,
        motion=True,
        light=1200,
        gas=800,
        current=0.5,
        power=100.0,
    )

    data = sensor.to_dict()

    assert data["temperature"] == 25.0
    assert data["humidity"] == 60.0
    assert data["motion"] is True


def test_ai_prediction():

    prediction = AIPrediction(
        state="NORMAL",
        risk="LOW",
        recommendation="NONE",
        reason="Environment is normal.",
        confidence=0.95,
    )

    data = prediction.to_dict()

    assert data["state"] == "NORMAL"
    assert data["risk"] == "LOW"
    assert data["recommendation"] == "NONE"


def test_sensor_validation():

    sensor = SensorData(
        temperature=25.0,
        humidity=60.0,
        motion=True,
        light=1200,
        gas=800,
        current=0.5,
        power=100.0,
    )

    preprocessor = SensorPreprocessor()

    assert preprocessor.validate(sensor) is True


def test_invalid_temperature():

    sensor = SensorData(
        temperature=100.0,
        humidity=60.0,
        motion=True,
        light=1200,
        gas=800,
        current=0.5,
        power=100.0,
    )

    preprocessor = SensorPreprocessor()

    assert preprocessor.validate(sensor) is False


def test_normalization():

    sensor = SensorData(
        temperature=25.0,
        humidity=50.0,
        motion=True,
        light=2047,
        gas=2047,
        current=15.0,
        power=1500.0,
    )

    preprocessor = SensorPreprocessor()

    normalized = preprocessor.normalize(sensor)

    assert 0.0 <= normalized["temperature"] <= 1.0
    assert 0.0 <= normalized["humidity"] <= 1.0
    assert normalized["motion"] == 1.0
    assert 0.0 <= normalized["light"] <= 1.0
    assert 0.0 <= normalized["gas"] <= 1.0
    assert 0.0 <= normalized["current"] <= 1.0
    assert 0.0 <= normalized["power"] <= 1.0

def test_feature_engineering():

    sensor = SensorData(
        temperature=31.5,
        humidity=76.0,
        motion=True,
        light=350,
        gas=1100,
        current=0.8,
        power=180.0,
    )

    engineer = FeatureEngineer()

    features = engineer.transform(sensor)

    assert features["temperature_high"] == 1
    assert features["humidity_high"] == 1
    assert features["person_present"] == 1
    assert features["room_dark"] == 1
    assert features["occupied_and_hot"] == 1


def test_normal_environment():

    sensor = SensorData(
        temperature=24.0,
        humidity=55.0,
        motion=False,
        light=2000,
        gas=800,
        current=0.5,
        power=100.0,
    )

    engineer = FeatureEngineer()

    features = engineer.transform(sensor)

    assert features["temperature_high"] == 0
    assert features["humidity_high"] == 0
    assert features["person_present"] == 0
    assert features["room_dark"] == 0
    assert features["gas_warning"] == 0