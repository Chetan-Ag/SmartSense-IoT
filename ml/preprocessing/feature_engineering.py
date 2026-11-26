from ml.schemas.sensor_schema import SensorData


class FeatureEngineer:
    """
    Creates meaningful features from SmartSense sensor readings.
    """

    def transform(self, sensor: SensorData) -> dict:

        features = {
            # Original measurements
            "temperature": sensor.temperature,
            "humidity": sensor.humidity,
            "motion": int(sensor.motion),
            "light": sensor.light,
            "gas": sensor.gas,
            "current": sensor.current,
            "power": sensor.power,

            # Environmental features
            "temperature_high": int(sensor.temperature >= 30),
            "temperature_low": int(sensor.temperature <= 18),

            "humidity_high": int(sensor.humidity >= 70),
            "humidity_low": int(sensor.humidity <= 30),

            # Occupancy
            "person_present": int(sensor.motion),

            # Lighting
            "room_dark": int(sensor.light < 1000),
            "room_bright": int(sensor.light > 3000),

            # Gas
            "gas_warning": int(sensor.gas >= 2500),
            "gas_critical": int(sensor.gas >= 3500),

            # Energy
            "high_current": int(sensor.current >= 5),
            "high_power": int(sensor.power >= 1000),
        }

        # ----------------------------------
        # Comfort score
        # ----------------------------------

        comfort_score = 100

        if sensor.temperature >= 30:
            comfort_score -= 30

        elif sensor.temperature >= 27:
            comfort_score -= 15

        elif sensor.temperature <= 18:
            comfort_score -= 20

        if sensor.humidity >= 75:
            comfort_score -= 20

        elif sensor.humidity <= 30:
            comfort_score -= 15

        comfort_score = max(
            0,
            min(100, comfort_score)
        )

        features["comfort_score"] = comfort_score

        # ----------------------------------
        # Occupancy + environment
        # ----------------------------------

        features["occupied_and_hot"] = int(
            sensor.motion
            and sensor.temperature >= 27
        )

        features["occupied_and_dark"] = int(
            sensor.motion
            and sensor.light < 1000
        )

        features["occupied_and_comfortable"] = int(
            sensor.motion
            and 18 <= sensor.temperature < 27
            and 30 <= sensor.humidity < 75
        )

        return features