/* ============================================================
   SMARTSENSE DASHBOARD
   Final Frontend Controller
   ============================================================ */

"use strict";


/* ============================================================
   CONFIGURATION
   ============================================================ */

const API_BASE = "http://127.0.0.1:8000";


const API = {

    status: `${API_BASE}/api/status`,

    dashboard: `${API_BASE}/api/dashboard`,

    sensorLatest: `${API_BASE}/api/sensors/latest`,

    sensorHistory: `${API_BASE}/api/sensors/history?limit=100`,

    aiLatest: `${API_BASE}/api/ai/latest`,

    decisionLatest: `${API_BASE}/api/decision/latest`,

    events: `${API_BASE}/api/events?limit=50`

};


/* ============================================================
   DOM HELPERS
   ============================================================ */

function $(id) {

    return document.getElementById(id);

}


function setText(id, value) {

    const element = $(id);

    if (!element) {
        return;
    }

    element.textContent =
        value === null ||
        value === undefined ||
        value === ""
            ? "--"
            : String(value);

}


/* ============================================================
   NUMBER HELPERS
   ============================================================ */

function numberValue(value, decimals = 1) {

    const number = Number(value);

    if (!Number.isFinite(number)) {
        return "--";
    }

    return number.toFixed(decimals);

}


function formatTemperature(value) {

    return numberValue(value, 1);

}


function formatHumidity(value) {

    return numberValue(value, 1);

}


function formatCurrent(value) {

    return numberValue(value, 2);

}


function formatPower(value) {

    return numberValue(value, 1);

}


/* ============================================================
   DATE / TIME
   ============================================================ */

function formatDateTime(timestamp) {

    if (!timestamp) {
        return "--";
    }

    const date = new Date(timestamp);

    if (Number.isNaN(date.getTime())) {
        return String(timestamp);
    }

    return date.toLocaleString(
        undefined,
        {
            year: "numeric",
            month: "numeric",
            day: "numeric",
            hour: "numeric",
            minute: "2-digit",
            second: "2-digit"
        }
    );

}


function updateLastUpdated(timestamp) {

    const element = $("lastUpdated");

    if (!element) {
        return;
    }

    if (!timestamp) {

        element.textContent =
            "No data";

        return;
    }

    element.textContent =
        formatDateTime(timestamp);

}


/* ============================================================
   STATUS CLASS HELPERS
   ============================================================ */

function normalizeStatus(value) {

    return String(
        value || ""
    )
        .trim()
        .toUpperCase();

}


function statusClass(value) {

    const status =
        normalizeStatus(value);

    if (
        status === "CRITICAL" ||
        status === "DANGER" ||
        status === "ERROR"
    ) {

        return "critical";

    }

    if (
        status === "WARNING" ||
        status === "HIGH" ||
        status === "MEDIUM"
    ) {

        return "warning";

    }

    return "normal";

}


/* ============================================================
   SET BADGE
   ============================================================ */

function setBadge(
    id,
    value,
    fallback = "--"
) {

    const element = $(id);

    if (!element) {
        return;
    }

    const text =
        value === null ||
        value === undefined ||
        value === ""
            ? fallback
            : String(value);

    element.textContent = text;

    element.classList.remove(
        "normal",
        "safe",
        "warning",
        "critical",
        "danger"
    );

    const status =
        normalizeStatus(value);

    if (
        status === "SAFE" ||
        status === "NORMAL" ||
        status === "LOW"
    ) {

        element.classList.add(
            id === "safetyBadge"
                ? "safe"
                : "normal"
        );

        return;
    }

    if (
        status === "WARNING" ||
        status === "MEDIUM" ||
        status === "HIGH"
    ) {

        element.classList.add(
            "warning"
        );

        return;
    }

    if (
        status === "CRITICAL" ||
        status === "DANGER" ||
        status === "ERROR"
    ) {

        element.classList.add(
            "critical"
        );

        return;
    }

    element.classList.add(
        "normal"
    );

}


/* ============================================================
   MINI SENSOR STATUS
   ============================================================ */

function setMiniStatus(
    id,
    text,
    status = "normal"
) {

    const element = $(id);

    if (!element) {
        return;
    }

    element.textContent = text;

    element.classList.remove(
        "normal",
        "warning",
        "critical"
    );

    element.classList.add(
        status
    );

}


/* ============================================================
   SENSOR STATUS LOGIC
   ============================================================ */

function updateSensorStatuses(sensor) {

    if (!sensor) {
        return;
    }


    /* TEMPERATURE */

    const temperature =
        Number(sensor.temperature);

    if (Number.isFinite(temperature)) {

        if (temperature >= 35) {

            setMiniStatus(
                "temperatureStatus",
                "CRITICAL",
                "critical"
            );

        } else if (temperature >= 30) {

            setMiniStatus(
                "temperatureStatus",
                "HIGH",
                "warning"
            );

        } else {

            setMiniStatus(
                "temperatureStatus",
                "NORMAL",
                "normal"
            );

        }

    }


    /* HUMIDITY */

    const humidity =
        Number(sensor.humidity);

    if (Number.isFinite(humidity)) {

        if (
            humidity >= 85 ||
            humidity < 30
        ) {

            setMiniStatus(
                "humidityStatus",
                "WARNING",
                "warning"
            );

        } else {

            setMiniStatus(
                "humidityStatus",
                "NORMAL",
                "normal"
            );

        }

    }


    /* MOTION */

    const motion =
        Boolean(sensor.motion);

    setMiniStatus(
        "motionStatus",
        motion
            ? "MONITORING"
            : "MONITORING",
        "normal"
    );


    /* LIGHT */

    const light =
        Number(sensor.light);

    if (Number.isFinite(light)) {

        if (light < 500) {

            setMiniStatus(
                "lightStatus",
                "LOW",
                "warning"
            );

        } else {

            setMiniStatus(
                "lightStatus",
                "ACTIVE",
                "normal"
            );

        }

    }


    /* GAS */

    const gas =
        Number(sensor.gas);

    if (Number.isFinite(gas)) {

        if (gas >= 3000) {

            setMiniStatus(
                "gasStatus",
                "CRITICAL",
                "critical"
            );

        } else if (gas >= 2000) {

            setMiniStatus(
                "gasStatus",
                "HIGH",
                "warning"
            );

        } else {

            setMiniStatus(
                "gasStatus",
                "MONITORING",
                "normal"
            );

        }

    }


    /* CURRENT */

    const current =
        Number(sensor.current);

    if (Number.isFinite(current)) {

        if (current >= 5) {

            setMiniStatus(
                "currentStatus",
                "HIGH",
                "critical"
            );

        } else if (current >= 4) {

            setMiniStatus(
                "currentStatus",
                "ACTIVE",
                "warning"
            );

        } else {

            setMiniStatus(
                "currentStatus",
                "ACTIVE",
                "normal"
            );

        }

    }


    /* POWER */

    const power =
        Number(sensor.power);

    if (Number.isFinite(power)) {

        if (power >= 1500) {

            setMiniStatus(
                "powerStatus",
                "CRITICAL",
                "critical"
            );

        } else if (power >= 1000) {

            setMiniStatus(
                "powerStatus",
                "HIGH",
                "warning"
            );

        } else {

            setMiniStatus(
                "powerStatus",
                "MONITORING",
                "normal"
            );

        }

    }

}


/* ============================================================
   UPDATE SENSOR CARDS
   ============================================================ */

function updateSensorCards(sensor) {

    if (!sensor) {

        setText(
            "temperature",
            "--"
        );

        setText(
            "humidity",
            "--"
        );

        setText(
            "motion",
            "--"
        );

        setText(
            "light",
            "--"
        );

        setText(
            "gas",
            "--"
        );

        setText(
            "current",
            "--"
        );

        setText(
            "power",
            "--"
        );

        return;
    }


    setText(
        "temperature",
        formatTemperature(
            sensor.temperature
        )
    );


    setText(
        "humidity",
        formatHumidity(
            sensor.humidity
        )
    );


    setText(
        "motion",
        Boolean(sensor.motion)
            ? "DETECTED"
            : "NONE"
    );


    setText(
        "light",
        numberValue(
            sensor.light,
            0
        )
    );


    setText(
        "gas",
        numberValue(
            sensor.gas,
            0
        )
    );


    setText(
        "current",
        formatCurrent(
            sensor.current
        )
    );


    setText(
        "power",
        formatPower(
            sensor.power
        )
    );


    updateSensorStatuses(
        sensor
    );

}


/* ============================================================
   UPDATE AI DATA
   ============================================================ */

function updateAI(ai) {

    if (!ai) {

        setBadge(
            "aiStateBadge",
            "--"
        );

        setText(
            "aiRisk",
            "--"
        );

        setText(
            "aiRecommendation",
            "--"
        );

        setText(
            "aiReason",
            "No AI prediction available."
        );

        setText(
            "aiStateLarge",
            "--"
        );

        setText(
            "aiRiskLarge",
            "--"
        );

        setText(
            "aiRecommendationLarge",
            "--"
        );

        setText(
            "aiReasonLarge",
            "No AI prediction available."
        );

        return;
    }


    const state =
        ai.state || "UNKNOWN";

    const risk =
        ai.risk || "LOW";

    const recommendation =
        ai.recommendation || "NONE";

    const reason =
        ai.reason ||
        "No explanation provided.";


    /* Overview */

    setBadge(
        "aiStateBadge",
        state
    );


    setText(
        "aiRisk",
        risk
    );


    setText(
        "aiRecommendation",
        recommendation
    );


    setText(
        "aiReason",
        reason
    );


    /* AI section */

    setText(
        "aiStateLarge",
        state
    );


    setText(
        "aiRiskLarge",
        risk
    );


    setText(
        "aiRecommendationLarge",
        recommendation
    );


    setText(
        "aiReasonLarge",
        reason
    );


    /* Large status color */

    const largeState =
        $("aiStateLarge");

    if (largeState) {

        largeState.classList.remove(
            "normal-text",
            "warning-text",
            "critical-text"
        );

        largeState.classList.add(
            `${statusClass(state)}-text`
        );

    }

}


/* ============================================================
   UPDATE DECISION
   ============================================================ */

function updateDecision(decision) {

    if (!decision) {

        setBadge(
            "safetyBadge",
            "--"
        );

        setText(
            "decisionAction",
            "--"
        );

        setText(
            "decisionSource",
            "--"
        );

        setText(
            "decisionReason",
            "No safety decision available."
        );

        setText(
            "decisionLarge",
            "--"
        );

        setText(
            "decisionRiskLarge",
            "--"
        );

        setText(
            "decisionSourceLarge",
            "--"
        );

        setText(
            "decisionReasonLarge",
            "No safety decision available."
        );

        return;
    }


    const action =
        decision.action || "NONE";

    const source =
        decision.source || "NONE";

    const risk =
        decision.risk || "LOW";

    const safe =
        Boolean(
            decision.safe
        );

    const reason =
        decision.reason ||
        "No decision explanation provided.";


    /* Overview */

    setBadge(
        "safetyBadge",
        safe
            ? "SAFE"
            : risk
    );


    setText(
        "decisionAction",
        action
    );


    setText(
        "decisionSource",
        source
    );


    setText(
        "decisionReason",
        reason
    );


    /* AI & Safety page */

    setText(
        "decisionLarge",
        action
    );


    setText(
        "decisionRiskLarge",
        risk
    );


    setText(
        "decisionSourceLarge",
        source
    );


    setText(
        "decisionReasonLarge",
        reason
    );


    /* Large decision colour */

    const largeDecision =
        $("decisionLarge");

    if (largeDecision) {

        largeDecision.classList.remove(
            "safe-text",
            "normal-text",
            "warning-text",
            "critical-text"
        );


        if (safe) {

            largeDecision.classList.add(
                "safe-text"
            );

        } else {

            largeDecision.classList.add(
                `${statusClass(risk)}-text`
            );

        }

    }

}


/* ============================================================
   SENSOR HISTORY
   ============================================================ */

function updateSensorHistory(data) {

    const table =
        $("sensorTable");

    if (!table) {
        return;
    }


    let rows = [];


    if (Array.isArray(data)) {

        rows = data;

    } else if (
        data &&
        Array.isArray(data.data)
    ) {

        rows = data.data;

    }


    if (!rows.length) {

        table.innerHTML = `
            <tr>
                <td
                    colspan="8"
                    class="empty-state"
                >
                    No sensor history available.
                </td>
            </tr>
        `;

        return;
    }


    table.innerHTML =
        rows.map(
            sensor => {

                const motion =
                    Boolean(
                        sensor.motion
                    )
                        ? "DETECTED"
                        : "NONE";


                return `
                    <tr>

                        <td>
                            ${escapeHTML(
                                formatDateTime(
                                    sensor.timestamp
                                )
                            )}
                        </td>

                        <td>
                            ${escapeHTML(
                                numberValue(
                                    sensor.temperature,
                                    1
                                )
                            )} °C
                        </td>

                        <td>
                            ${escapeHTML(
                                numberValue(
                                    sensor.humidity,
                                    1
                                )
                            )} %
                        </td>

                        <td>
                            ${motion}
                        </td>

                        <td>
                            ${escapeHTML(
                                numberValue(
                                    sensor.light,
                                    0
                                )
                            )}
                        </td>

                        <td>
                            ${escapeHTML(
                                numberValue(
                                    sensor.gas,
                                    0
                                )
                            )}
                        </td>

                        <td>
                            ${escapeHTML(
                                numberValue(
                                    sensor.current,
                                    2
                                )
                            )} A
                        </td>

                        <td>
                            ${escapeHTML(
                                numberValue(
                                    sensor.power,
                                    1
                                )
                            )} W
                        </td>

                    </tr>
                `;

            }
        )
        .join("");

}


/* ============================================================
   EVENTS
   ============================================================ */

function updateEvents(data) {

    const container =
        $("eventsList");

    if (!container) {
        return;
    }


    let events = [];


    if (Array.isArray(data)) {

        events = data;

    } else if (
        data &&
        Array.isArray(data.data)
    ) {

        events = data.data;

    }


    if (!events.length) {

        container.innerHTML = `
            <div class="empty-state">
                No system events available.
            </div>
        `;

        return;
    }


    container.innerHTML =
        events.map(
            event => {

                const severity =
                    normalizeStatus(
                        event.severity ||
                        "INFO"
                    );


                const eventType =
                    event.event_type ||
                    "SYSTEM";


                const message =
                    event.message ||
                    "No event description available.";


                return `
                    <div
                        class="event ${escapeHTML(
                            severity
                        )}"
                    >

                        <div class="event-top">

                            <span class="event-type">
                                ${escapeHTML(
                                    eventType
                                )}
                            </span>

                            <span class="event-time">
                                ${escapeHTML(
                                    formatDateTime(
                                        event.timestamp
                                    )
                                )}
                            </span>

                        </div>


                        <div class="event-message">
                            ${escapeHTML(
                                message
                            )}
                        </div>

                    </div>
                `;

            }
        )
        .join("");

}


/* ============================================================
   HTML ESCAPING
   ============================================================ */

function escapeHTML(value) {

    if (
        value === null ||
        value === undefined
    ) {

        return "";

    }


    return String(value)
        .replace(
            /&/g,
            "&amp;"
        )
        .replace(
            /</g,
            "&lt;"
        )
        .replace(
            />/g,
            "&gt;"
        )
        .replace(
            /"/g,
            "&quot;"
        )
        .replace(
            /'/g,
            "&#039;"
        );

}


/* ============================================================
   BACKEND STATUS
   ============================================================ */

function updateBackendStatus(
    online,
    text = null
) {

    const status =
        $("backendStatus");

    if (!status) {
        return;
    }


    if (online) {

        status.textContent =
            text || "Online";


        const indicator =
            document.querySelector(
                ".status-indicator"
            );


        if (indicator) {

            indicator.style.background =
                "#22c55e";

        }

    } else {

        status.textContent =
            text || "Offline";


        const indicator =
            document.querySelector(
                ".status-indicator"
            );


        if (indicator) {

            indicator.style.background =
                "#dc2626";

        }

    }

}


/* ============================================================
   FETCH JSON
   ============================================================ */

async function fetchJSON(
    url,
    options = {}
) {

    const response =
        await fetch(
            url,
            {
                cache: "no-store",
                ...options
            }
        );


    if (!response.ok) {

        throw new Error(
            `HTTP ${response.status}: ${response.statusText}`
        );

    }


    return response.json();

}


/* ============================================================
   LOAD DASHBOARD
   ============================================================ */

async function loadDashboard() {

    try {

        const dashboard =
            await fetchJSON(
                API.dashboard
            );


        updateSensorCards(
            dashboard.sensor
        );


        updateAI(
            dashboard.ai
        );


        updateDecision(
            dashboard.decision
        );


        if (dashboard.sensor) {

            updateLastUpdated(
                dashboard.sensor.timestamp
            );

        }


        updateBackendStatus(
            true,
            "Online"
        );


        return dashboard;

    } catch (error) {

        console.error(
            "Dashboard API error:",
            error
        );


        updateBackendStatus(
            false,
            "Offline"
        );


        return null;

    }

}


/* ============================================================
   LOAD SENSOR HISTORY
   ============================================================ */

async function loadSensorHistory() {

    try {

        const data =
            await fetchJSON(
                API.sensorHistory
            );


        updateSensorHistory(
            data
        );

    } catch (error) {

        console.error(
            "Sensor history error:",
            error
        );


        const table =
            $("sensorTable");


        if (table) {

            table.innerHTML = `
                <tr>
                    <td
                        colspan="8"
                        class="empty-state"
                    >
                        Unable to load sensor history.
                    </td>
                </tr>
            `;

        }

    }

}


/* ============================================================
   LOAD EVENTS
   ============================================================ */

async function loadEvents() {

    try {

        const data =
            await fetchJSON(
                API.events
            );


        updateEvents(
            data
        );

    } catch (error) {

        console.error(
            "Events API error:",
            error
        );


        const container =
            $("eventsList");


        if (container) {

            container.innerHTML = `
                <div class="empty-state">
                    Unable to load system events.
                </div>
            `;

        }

    }

}


/* ============================================================
   LOAD ALL DATA
   ============================================================ */

async function loadAllData() {

    const refresh =
        $("refreshButton");


    if (refresh) {

        refresh.classList.add(
            "loading"
        );

    }


    try {

        await Promise.all([
            loadDashboard(),
            loadSensorHistory(),
            loadEvents()
        ]);

    } finally {

        if (refresh) {

            refresh.classList.remove(
                "loading"
            );

        }

    }

}


/* ============================================================
   NAVIGATION
   ============================================================ */

function setupNavigation() {

    const navItems =
        document.querySelectorAll(
            ".nav-item"
        );


    const sections =
        document.querySelectorAll(
            ".dashboard-section"
        );


    navItems.forEach(
        button => {

            button.addEventListener(
                "click",
                () => {

                    const sectionId =
                        button.dataset.section;


                    if (!sectionId) {
                        return;
                    }


                    navItems.forEach(
                        item => {

                            item.classList.remove(
                                "active"
                            );

                        }
                    );


                    button.classList.add(
                        "active"
                    );


                    sections.forEach(
                        section => {

                            section.classList.toggle(
                                "active",
                                section.id ===
                                sectionId
                            );

                        }
                    );


                    /*
                     * Refresh section-specific data
                     * when the user opens it.
                     */

                    if (
                        sectionId ===
                        "sensors"
                    ) {

                        loadSensorHistory();

                    }


                    if (
                        sectionId ===
                        "events"
                    ) {

                        loadEvents();

                    }

                }
            );

        }
    );

}


/* ============================================================
   REFRESH BUTTON
   ============================================================ */

function setupRefresh() {

    const button =
        $("refreshButton");


    if (!button) {
        return;
    }


    button.addEventListener(
        "click",
        async () => {

            await loadAllData();

        }
    );

}


/* ============================================================
   BACKEND HEALTH CHECK
   ============================================================ */

async function checkBackend() {

    try {

        await fetchJSON(
            API.status
        );


        updateBackendStatus(
            true,
            "Online"
        );


        return true;

    } catch (error) {

        console.warn(
            "Backend health check failed:",
            error
        );


        updateBackendStatus(
            false,
            "Offline"
        );


        return false;

    }

}


/* ============================================================
   AUTO REFRESH
   ============================================================ */

let refreshTimer = null;


function startAutoRefresh() {

    if (refreshTimer) {

        clearInterval(
            refreshTimer
        );

    }


    /*
     * Refresh every 5 seconds.
     *
     * This is enough for the dashboard to feel
     * real-time without continuously hammering
     * the FastAPI server.
     */

    refreshTimer =
        setInterval(
            () => {

                loadDashboard();

            },
            5000
        );

}


/* ============================================================
   INITIALIZATION
   ============================================================ */

async function initializeDashboard() {

    console.log(
        "SmartSense dashboard starting..."
    );


    setupNavigation();


    setupRefresh();


    await checkBackend();


    await loadAllData();


    startAutoRefresh();


    console.log(
        "SmartSense dashboard ready."
    );

}


/* ============================================================
   START
   ============================================================ */

if (
    document.readyState ===
    "loading"
) {

    document.addEventListener(
        "DOMContentLoaded",
        initializeDashboard
    );

} else {

    initializeDashboard();

}