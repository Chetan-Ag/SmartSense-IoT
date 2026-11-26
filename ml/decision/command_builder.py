from ml.schemas.command_schema import ActuatorCommand


class CommandBuilder:
    """
    Converts the final ActuatorDecision into a
    standardized command for the ESP32.
    """

    # Actions that the ESP32 is allowed to receive.
    ALLOWED_ACTIONS = {
        "NONE",
        "LIGHT_ON",
        "LIGHT_OFF",
        "FAN_ON",
        "FAN_OFF",
        "AC_ON",
        "AC_OFF",
        "ALERT",
        "POWER_CUTOFF",
    }

    # Optional mapping from logical action to device.
    DEVICE_MAP = {
        "LIGHT_ON": "LIGHT",
        "LIGHT_OFF": "LIGHT",
        "FAN_ON": "FAN",
        "FAN_OFF": "FAN",
        "AC_ON": "AC",
        "AC_OFF": "AC",
        "ALERT": "ALERT",
        "POWER_CUTOFF": "MAIN_POWER",
        "NONE": None,
    }

    @classmethod
    def build(cls, decision):
        """
        Build an ActuatorCommand from an ActuatorDecision.

        Args:
            decision: dictionary returned by ActuatorDecision.decide()

        Returns:
            ActuatorCommand
        """

        action = decision.get(
            "action",
            "NONE",
        )

        source = decision.get(
            "source",
            "NONE",
        )

        risk = decision.get(
            "risk",
            "LOW",
        )

        safe = decision.get(
            "safe",
            True,
        )

        reason = decision.get(
            "reason",
            "",
        )

        # -----------------------------------------------------
        # Validate action
        # -----------------------------------------------------

        if action not in cls.ALLOWED_ACTIONS:
            action = "NONE"
            source = "SYSTEM"
            reason = (
                "Invalid actuator action was replaced "
                "with NONE."
            )

        # -----------------------------------------------------
        # Determine target device
        # -----------------------------------------------------

        device = cls.DEVICE_MAP.get(action)

        # -----------------------------------------------------
        # Build command
        # -----------------------------------------------------

        return ActuatorCommand(
            action=action,
            source=source,
            risk=risk,
            safe=bool(safe),
            reason=reason,
            device=device,
        )