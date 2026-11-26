class SafetyRules:
    """
    Deterministic safety rules for SmartSense.

    Safety rules have priority over AI recommendations.

    Returned fields:
        level   -> NORMAL / WARNING / CRITICAL
        risk    -> LOW / HIGH / CRITICAL
        safe    -> whether normal operation is considered safe
        issues  -> detected safety issues
        actions -> recommended deterministic actions
    """

    # =========================
    # Temperature thresholds
    # =========================

    HIGH_TEMPERATURE = 35.0
    CRITICAL_TEMPERATURE = 40.0

    # =========================
    # Gas thresholds
    # =========================

    HIGH_GAS = 1500.0
    CRITICAL_GAS = 2500.0

    # =========================
    # Current thresholds
    # =========================

    HIGH_CURRENT = 2.0
    CRITICAL_CURRENT = 10.0

    # =========================
    # Power thresholds
    # =========================

    HIGH_POWER = 400.0
    CRITICAL_POWER = 700.0

    @classmethod
    def evaluate(cls, sensor_data):
        """
        Evaluate actual sensor values.

        Returns:
            dict containing level, risk, safe,
            issues and actions.
        """

        temperature = float(
            sensor_data["temperature"]
        )

        gas = float(
            sensor_data["gas"]
        )

        current = float(
            sensor_data["current"]
        )

        power = float(
            sensor_data["power"]
        )

        issues = []
        actions = []

        # =====================================================
        # CRITICAL CONDITIONS
        # =====================================================

        if temperature >= cls.CRITICAL_TEMPERATURE:

            issues.append(
                "CRITICAL_TEMPERATURE"
            )

            actions.append(
                "ALERT"
            )

        if gas >= cls.CRITICAL_GAS:

            issues.append(
                "CRITICAL_GAS"
            )

            actions.append(
                "ALERT"
            )

        if current >= cls.CRITICAL_CURRENT:

            issues.append(
                "CRITICAL_CURRENT"
            )

            actions.append(
                "POWER_CUTOFF"
            )

        if power >= cls.CRITICAL_POWER:

            issues.append(
                "CRITICAL_POWER"
            )

            actions.append(
                "POWER_CUTOFF"
            )

        if issues:

            return {
                "level": "CRITICAL",
                "risk": "CRITICAL",
                "safe": False,
                "issues": issues,
                "actions": actions,
            }

        # =====================================================
        # HIGH / WARNING CONDITIONS
        # =====================================================

        if temperature >= cls.HIGH_TEMPERATURE:

            issues.append(
                "HIGH_TEMPERATURE"
            )

            actions.append(
                "FAN_ON"
            )

        if gas >= cls.HIGH_GAS:

            issues.append(
                "HIGH_GAS"
            )

            actions.append(
                "ALERT"
            )

        if current >= cls.HIGH_CURRENT:

            issues.append(
                "HIGH_CURRENT"
            )

            actions.append(
                "ALERT"
            )

        if power >= cls.HIGH_POWER:

            issues.append(
                "HIGH_POWER"
            )

            actions.append(
                "POWER_CUTOFF"
            )

        if issues:

            return {
                "level": "WARNING",
                "risk": "HIGH",
                "safe": False,
                "issues": issues,
                "actions": actions,
            }

        # =====================================================
        # NORMAL
        # =====================================================

        return {
            "level": "NORMAL",
            "risk": "LOW",
            "safe": True,
            "issues": [],
            "actions": [],
        }