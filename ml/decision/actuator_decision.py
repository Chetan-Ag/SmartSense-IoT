from ml.decision.safety_rules import SafetyRules


class ActuatorDecision:
    """
    Converts sensor data and AI prediction into
    the final actuator decision.

    Deterministic safety rules always have priority
    over AI recommendations.
    """

    @staticmethod
    def decide(sensor_data, prediction):

        safety = SafetyRules.evaluate(
            sensor_data
        )

        risk = safety["risk"]
        issues = safety["issues"]

        # =====================================================
        # CRITICAL SAFETY CONDITION
        # =====================================================

        if risk == "CRITICAL":

            return {
                "action": "ALERT",
                "source": "SAFETY_RULE",
                "risk": "CRITICAL",
                "safe": False,
                "reason": (
                    "Critical safety condition detected: "
                    + ", ".join(issues)
                ),
            }

        # =====================================================
        # HIGH TEMPERATURE
        # =====================================================

        if "HIGH_TEMPERATURE" in issues:

            return {
                "action": "FAN_ON",
                "source": "SAFETY_RULE",
                "risk": "HIGH",
                "safe": False,
                "reason": (
                    "High temperature detected. "
                    "Fan should be activated."
                ),
            }

        # =====================================================
        # HIGH GAS
        # =====================================================

        if "HIGH_GAS" in issues:

            return {
                "action": "ALERT",
                "source": "SAFETY_RULE",
                "risk": "HIGH",
                "safe": False,
                "reason": (
                    "High gas level detected."
                ),
            }

        # =====================================================
        # HIGH CURRENT
        # =====================================================

        if "HIGH_CURRENT" in issues:

            return {
                "action": "ALERT",
                "source": "SAFETY_RULE",
                "risk": "HIGH",
                "safe": False,
                "reason": (
                    "High electrical current detected."
                ),
            }

        # =====================================================
        # HIGH POWER
        # =====================================================

        if "HIGH_POWER" in issues:

            return {
                "action": "ALERT",
                "source": "SAFETY_RULE",
                "risk": "HIGH",
                "safe": False,
                "reason": (
                    "High power consumption detected."
                ),
            }

        # =====================================================
        # NORMAL ENVIRONMENT
        # =====================================================

        ai_action = getattr(
            prediction,
            "recommendation",
            "NONE",
        )

        ai_risk = getattr(
            prediction,
            "risk",
            "LOW",
        )

        ai_reason = getattr(
            prediction,
            "reason",
            "Environment is normal.",
        )

        # =====================================================
        # NO AI ACTION
        # =====================================================

        if ai_action == "NONE":

            return {
                "action": "NONE",
                "source": "NONE",
                "risk": "LOW",
                "safe": True,
                "reason": ai_reason,
            }

        # =====================================================
        # ALLOWED AI ACTIONS
        # =====================================================

        allowed_actions = {
            "LIGHT_ON",
            "LIGHT_OFF",
            "FAN_ON",
            "FAN_OFF",
            "AC_ON",
            "AC_OFF",
        }

        if ai_action not in allowed_actions:

            return {
                "action": "NONE",
                "source": "NONE",
                "risk": "LOW",
                "safe": True,
                "reason": (
                    "No valid actuator action "
                    "was recommended."
                ),
            }

        # =====================================================
        # VALID AI ACTION
        # =====================================================

        return {
            "action": ai_action,
            "source": "AI",
            "risk": ai_risk,
            "safe": True,
            "reason": ai_reason,
        }