from typing import Optional
import json

from huggingface_hub import InferenceClient

from config.settings import HF_TOKEN, HF_MODEL


class HuggingFaceModel:
    """
    SmartSense AI model wrapper.

    Primary:
        Hugging Face Inference API

    Fallback:
        Local deterministic sensor analysis

    The fallback exists so that SmartSense can continue
    operating when the external AI service is unavailable.

    IMPORTANT:
        This class only produces an AI/recommendation result.
        It does NOT directly control hardware.
        The Safety Engine remains the final authority.
    """

    def __init__(
        self,
        model: Optional[str] = None,
    ):
        self.model = model or HF_MODEL

        self.client = InferenceClient(
            api_key=HF_TOKEN,
            provider="auto",
        )

    # =========================================================
    # AI ANALYSIS
    # =========================================================

    def analyze(self, sensor_data: dict) -> str:
        """
        Analyze SmartSense sensor data.

        Attempts Hugging Face first.
        If the external AI service fails for any reason,
        use the local fallback analyzer.

        Always returns a JSON string.
        """

        # -----------------------------------------------------
        # Explicit sensor facts
        # -----------------------------------------------------

        temperature = sensor_data.get("temperature")
        humidity = sensor_data.get("humidity")
        motion = sensor_data.get("motion")
        light = sensor_data.get("light")
        gas = sensor_data.get("gas")
        current = sensor_data.get("current")
        power = sensor_data.get("power")

        motion_text = (
            "MOTION DETECTED"
            if bool(motion)
            else "NO MOTION DETECTED"
        )

        prompt = f"""
You are the AI reasoning component of SmartSense,
an intelligent room monitoring system.

Analyze the following sensor readings.

IMPORTANT:
You MUST use the sensor values exactly as provided.
You MUST NOT invent, change, or contradict any sensor value.

SENSOR DATA:

temperature = {temperature} °C
humidity = {humidity} %
motion = {motion}
light = {light}
gas = {gas}
current = {current} A
power = {power} W

IMPORTANT MOTION FACT:

{motion_text}

If motion is true, your reason MUST indicate that motion is detected.

If motion is false, your reason MUST indicate that no motion is detected.

Do NOT say "no motion detected" when motion=true.

Do NOT say "motion detected" when motion=false.

Sensor meanings:

- temperature: room temperature in Celsius
- humidity: relative humidity percentage
- motion: whether a person is detected
- light: raw room-light sensor value from 0 to 4095
- gas: raw gas sensor value from 0 to 4095
- current: approximate electrical current in amperes
- power: approximate electrical power in watts

Return ONLY valid JSON.

Required format:

{{
    "state": "NORMAL",
    "risk": "LOW",
    "recommendation": "NONE",
    "reason": "short explanation based only on the supplied sensor values"
}}

Allowed state values:

NORMAL
COMFORT
WARNING
CRITICAL

Allowed risk values:

LOW
MEDIUM
HIGH

Allowed recommendation values:

NONE
FAN_ON
LIGHT_ON
ALERT

Reason requirements:

1. Mention the important environmental conditions.
2. Accurately describe motion status.
3. Mention important electrical conditions when relevant.
4. Do not invent measurements.
5. Do not contradict the supplied sensor values.
6. Keep the reason concise.
7. Do not directly control hardware.

The AI provides analysis and recommendations only.
The independent SmartSense Safety Engine has final authority
over safety decisions and hardware actions.
"""

        try:

            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "You are the SmartSense environmental "
                            "analysis component. "
                            "Use sensor values exactly as provided. "
                            "Never contradict sensor values. "
                            "Return only valid JSON."
                        ),
                    },
                    {
                        "role": "user",
                        "content": prompt,
                    },
                ],
                max_tokens=250,
                temperature=0.1,
            )

            content = response.choices[0].message.content

            if content:
                return content

        except Exception as error:

            print(
                f"[SmartSense AI] Hugging Face unavailable: "
                f"{type(error).__name__}: {error}"
            )

        # -----------------------------------------------------
        # FALLBACK
        # -----------------------------------------------------

        print(
            "[SmartSense AI] Using local fallback analysis."
        )

        return self._fallback_analysis(sensor_data)

    # =========================================================
    # FALLBACK ANALYSIS
    # =========================================================

    @staticmethod
    def _fallback_analysis(sensor_data: dict) -> str:
        """
        Deterministic fallback analysis.

        This is NOT a replacement for the AI model.
        It simply keeps the software pipeline operational
        when the external AI service is unavailable.

        The explanation is generated directly from the
        supplied sensor values so it cannot contradict them.
        """

        temperature = float(
            sensor_data.get("temperature", 0)
        )

        humidity = float(
            sensor_data.get("humidity", 0)
        )

        motion_value = sensor_data.get(
            "motion",
            False,
        )

        # Handle both boolean and numeric motion values.
        if isinstance(motion_value, str):

            motion = motion_value.lower() in (
                "true",
                "1",
                "yes",
                "detected",
            )

        else:

            motion = bool(motion_value)

        light = float(
            sensor_data.get("light", 0)
        )

        gas = float(
            sensor_data.get("gas", 0)
        )

        current = float(
            sensor_data.get("current", 0)
        )

        power = float(
            sensor_data.get("power", 0)
        )

        # -----------------------------------------------------
        # Human-readable sensor descriptions
        # -----------------------------------------------------

        motion_description = (
            "motion is detected"
            if motion
            else "no motion is detected"
        )

        # -----------------------------------------------------
        # Critical gas condition
        # -----------------------------------------------------

        if gas >= 3000:

            return json.dumps({
                "state": "CRITICAL",
                "risk": "HIGH",
                "recommendation": "ALERT",
                "reason": (
                    f"Gas sensor reading is critically high; "
                    f"{motion_description}. "
                    f"Immediate safety attention is recommended."
                ),
            })

        # -----------------------------------------------------
        # High temperature
        # -----------------------------------------------------

        if temperature >= 35:

            return json.dumps({
                "state": "WARNING",
                "risk": "HIGH",
                "recommendation": "FAN_ON",
                "reason": (
                    f"Room temperature is high at "
                    f"{temperature:.1f} °C; "
                    f"humidity is {humidity:.1f}% and "
                    f"{motion_description}. "
                    f"Activating ventilation is recommended."
                ),
            })

        # -----------------------------------------------------
        # Warm / uncomfortable environment
        # -----------------------------------------------------

        if temperature >= 28 or humidity >= 75:

            return json.dumps({
                "state": "COMFORT",
                "risk": "MEDIUM",
                "recommendation": "FAN_ON",
                "reason": (
                    f"Temperature is {temperature:.1f} °C and "
                    f"humidity is {humidity:.1f}%; "
                    f"{motion_description}. "
                    f"The environment is above the preferred "
                    f"comfort range."
                ),
            })

        # -----------------------------------------------------
        # Low light + human presence
        # -----------------------------------------------------

        if motion and light < 500:

            return json.dumps({
                "state": "COMFORT",
                "risk": "LOW",
                "recommendation": "LIGHT_ON",
                "reason": (
                    f"{motion_description} while the light "
                    f"sensor reading is low at {light:.0f}. "
                    f"Turning the light on is recommended."
                ),
            })

        # -----------------------------------------------------
        # Electrical warning
        # -----------------------------------------------------

        if current >= 5 or power >= 1000:

            return json.dumps({
                "state": "WARNING",
                "risk": "HIGH",
                "recommendation": "ALERT",
                "reason": (
                    f"Electrical consumption is unusually high "
                    f"at {current:.2f} A and {power:.1f} W; "
                    f"{motion_description}. "
                    f"The electrical condition should be reviewed."
                ),
            })

        # -----------------------------------------------------
        # Normal environment
        # -----------------------------------------------------

        return json.dumps({
            "state": "NORMAL",
            "risk": "LOW",
            "recommendation": "NONE",
            "reason": (
                f"Temperature is {temperature:.1f} °C, "
                f"humidity is {humidity:.1f}%, and "
                f"{motion_description}; "
                f"light and gas levels are normal, "
                f"and current and power are stable."
            ),
        })