from dataclasses import dataclass
from typing import Optional


@dataclass
class AIPrediction:
    state: str
    risk: str
    recommendation: str
    reason: str
    confidence: Optional[float] = None

    def to_dict(self) -> dict:
        return {
            "state": self.state,
            "risk": self.risk,
            "recommendation": self.recommendation,
            "reason": self.reason,
            "confidence": self.confidence,
        }