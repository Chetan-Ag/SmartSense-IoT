from dataclasses import dataclass, asdict
from typing import Optional


@dataclass
class ActuatorCommand:
    """
    Standard command sent from the SmartSense backend
    to the ESP32 through MQTT.
    """

    action: str
    source: str
    risk: str
    safe: bool
    reason: str
    device: Optional[str] = None

    def to_dict(self):
        """
        Convert the command into a dictionary
        suitable for JSON serialization.
        """

        return asdict(self)

    def to_json_dict(self):
        """
        Return a JSON-friendly dictionary while
        removing optional fields that are not set.
        """

        data = self.to_dict()

        if self.device is None:
            data.pop("device", None)

        return data