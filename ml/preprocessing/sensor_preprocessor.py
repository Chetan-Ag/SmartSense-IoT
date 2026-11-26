from ml.schemas.sensor_schema import SensorData


class SensorPreprocessor:
    """
    Validates and cleans raw SmartSense sensor data
    before it enters the AI/ML pipeline.
    """

    # Reasonable prototype limits
    MIN_TEMPERATURE = -10.0
    MAX_TEMPERATURE = 60.0

    MIN_HUMIDITY = 0.0
    MAX_HUMIDITY = 100.0

    MIN_LIGHT = 0.0
    MAX_LIGHT = 4095.0

    MIN_GAS = 0.0
    MAX_GAS = 4095.0

    MIN_CURRENT = 0.0
    MAX_CURRENT = 30.0

    MIN_POWER = 0.0

    def validate(self, sensor: SensorData) -> bool:
        """Check whether sensor values are within valid ranges."""

        if not (
            self.MIN_TEMPERATURE
            <= sensor.temperature
            <= self.MAX_TEMPERATURE
        ):
            return False

        if not (
            self.MIN_HUMIDITY
            <= sensor.humidity
            <= self.MAX_HUMIDITY
        ):
            return False

        if not (
            self.MIN_LIGHT
            <= sensor.light
            <= self.MAX_LIGHT
        ):
            return False

        if not (
            self.MIN_GAS
            <= sensor.gas
            <= self.MAX_GAS
        ):
            return False

        if not (
            self.MIN_CURRENT
            <= sensor.current
            <= self.MAX_CURRENT
        ):
            return False

        if sensor.power < self.MIN_POWER:
            return False

        return True

    def normalize(self, sensor: SensorData) -> dict:
        """
        Convert raw sensor values into normalized 0–1 values.
        """

        return {
            "temperature": self._normalize(
                sensor.temperature,
                self.MIN_TEMPERATURE,
                self.MAX_TEMPERATURE,
            ),

            "humidity": self._normalize(
                sensor.humidity,
                self.MIN_HUMIDITY,
                self.MAX_HUMIDITY,
            ),

            "motion": 1.0 if sensor.motion else 0.0,

            "light": self._normalize(
                sensor.light,
                self.MIN_LIGHT,
                self.MAX_LIGHT,
            ),

            "gas": self._normalize(
                sensor.gas,
                self.MIN_GAS,
                self.MAX_GAS,
            ),

            "current": self._normalize(
                sensor.current,
                self.MIN_CURRENT,
                self.MAX_CURRENT,
            ),

            "power": self._normalize(
                sensor.power,
                self.MIN_POWER,
                3000.0,
            ),
        }

    @staticmethod
    def _normalize(
        value: float,
        minimum: float,
        maximum: float,
    ) -> float:

        if maximum == minimum:
            return 0.0

        normalized = (
            (value - minimum)
            / (maximum - minimum)
        )

        return max(0.0, min(1.0, normalized))