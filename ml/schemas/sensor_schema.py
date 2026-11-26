from dataclasses import dataclass


@dataclass
class SensorData:
    temperature: float
    humidity: float
    motion: bool
    light: float
    gas: float
    current: float
    power: float

    def to_dict(self) -> dict:
        return {
            "temperature": self.temperature,
            "humidity": self.humidity,
            "motion": self.motion,
            "light": self.light,
            "gas": self.gas,
            "current": self.current,
            "power": self.power,
        }