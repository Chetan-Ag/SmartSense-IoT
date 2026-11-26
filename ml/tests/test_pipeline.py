from ml.pipeline import MLPipeline


def test_complete_ml_pipeline():

    sensor_data = {
        "temperature": 31.5,
        "humidity": 76.0,
        "motion": True,
        "light": 350,
        "gas": 1100,
        "current": 0.8,
        "power": 180.0,
    }

    pipeline = MLPipeline()

    result = pipeline.process(
        sensor_data
    )

    assert "sensor_data" in result
    assert "ai_prediction" in result
    assert "decision" in result

    assert result["sensor_data"]["temperature"] == 31.5

    print("\n========== ML PIPELINE ==========")

    print("\nSensor Data:")
    print(result["sensor_data"])

    print("\nAI Prediction:")
    print(result["ai_prediction"])

    print("\nFinal Decision:")
    print(result["decision"])

    print("\n=================================")