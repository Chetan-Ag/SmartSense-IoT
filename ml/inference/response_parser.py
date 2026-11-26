import json
import re

from ml.schemas.prediction_schema import AIPrediction


class ResponseParser:
    """
    Converts the raw Hugging Face model response into
    a validated AIPrediction object.
    """

    VALID_STATES = {
        "NORMAL",
        "COMFORT",
        "WARNING",
        "CRITICAL",
    }

    VALID_RISKS = {
        "LOW",
        "MEDIUM",
        "HIGH",
    }

    VALID_RECOMMENDATIONS = {
        "NONE",
        "FAN_ON",
        "LIGHT_ON",
        "ALERT",
    }

    def parse(self, response: str) -> AIPrediction:
        """
        Parse the model's response into AIPrediction.
        """

        data = self._extract_json(response)

        state = str(data.get("state", "NORMAL")).upper()
        risk = str(data.get("risk", "LOW")).upper()
        recommendation = str(
            data.get("recommendation", "NONE")
        ).upper()

        reason = str(
            data.get(
                "reason",
                "No explanation provided."
            )
        )

        confidence = data.get("confidence")

        # Validate state
        if state not in self.VALID_STATES:
            state = "NORMAL"

        # Validate risk
        if risk not in self.VALID_RISKS:
            risk = "LOW"

        # Validate recommendation
        if recommendation not in self.VALID_RECOMMENDATIONS:
            recommendation = "NONE"

        # Validate confidence
        if confidence is not None:
            try:
                confidence = float(confidence)
                confidence = max(
                    0.0,
                    min(1.0, confidence)
                )
            except (TypeError, ValueError):
                confidence = None

        return AIPrediction(
            state=state,
            risk=risk,
            recommendation=recommendation,
            reason=reason,
            confidence=confidence,
        )

    @staticmethod
    def _extract_json(response: str) -> dict:
        """
        Extract JSON even if the model wraps it in
        markdown code fences or additional text.
        """

        response = response.strip()

        # First attempt: entire response is JSON
        try:
            data = json.loads(response)

            if isinstance(data, dict):
                return data

        except json.JSONDecodeError:
            pass

        # Second attempt: remove markdown code fences
        cleaned = re.sub(
            r"```(?:json)?",
            "",
            response,
            flags=re.IGNORECASE,
        )

        cleaned = cleaned.replace("```", "").strip()

        try:
            data = json.loads(cleaned)

            if isinstance(data, dict):
                return data

        except json.JSONDecodeError:
            pass

        # Third attempt: find JSON object inside text
        match = re.search(
            r"\{.*\}",
            response,
            re.DOTALL,
        )

        if match:
            try:
                data = json.loads(match.group())

                if isinstance(data, dict):
                    return data

            except json.JSONDecodeError:
                pass

        # Nothing valid was found
        return {
            "state": "NORMAL",
            "risk": "LOW",
            "recommendation": "NONE",
            "reason": "Unable to parse AI response.",
            "confidence": None,
        }