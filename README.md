# 🏠 SmartSense – Intelligent IoT-Based Home Safety Monitoring System

<div align="center">
  <img src="https://img.shields.io/badge/ESP32-WROOM--32-E7352C?style=for-the-badge&logo=espressif&logoColor=white" alt="ESP32">
  <img src="https://img.shields.io/badge/FastAPI-Backend-009688?style=for-the-badge&logo=fastapi&logoColor=white" alt="FastAPI">
  <img src="https://img.shields.io/badge/MQTT-Messaging-660066?style=for-the-badge" alt="MQTT">
  <img src="https://img.shields.io/badge/SQLite-Database-003B57?style=for-the-badge&logo=sqlite&logoColor=white" alt="SQLite">
  <img src="https://img.shields.io/badge/Python-3.x-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python">
</div>

<div align="center">
  <h3>📡 Monitor • 🧠 Interpret • 🚨 Respond</h3>
  <p><em>An IoT-based smart-home safety system combining sensor monitoring, AI-assisted interpretation, and deterministic safety rules.</em></p>
</div>

---

## 🌟 Overview

**SmartSense** is an intelligent home-safety monitoring system designed to collect environmental and electrical measurements, process sensor data, identify potentially hazardous conditions, and present system status through a monitoring dashboard.

An ESP32-based hardware unit gathers readings from connected sensors and transmits telemetry through MQTT. A FastAPI backend receives and processes the data, stores relevant records, and coordinates AI-assisted interpretation with a deterministic safety engine.

A key design principle is that **AI interpretation does not act as the sole authority for safety decisions**. Rule-based checks provide a predictable safety layer, while AI can provide additional context and human-readable explanations.

---

## ✨ Features

### 📡 Multi-Sensor Monitoring
- Temperature and humidity monitoring using a DHT22 sensor.
- Motion detection using a PIR sensor.
- Ambient-light measurement using an LDR.
- Gas/smoke-related readings using an MQ-2 sensor.
- Electrical current measurement using an ACS712 sensor.
- Collection of multiple sensor readings through an ESP32 development board.

### 🔄 IoT Communication
- ESP32-based sensor data acquisition.
- MQTT-based telemetry communication.
- Broker integration using an MQTT service such as EMQX.
- Backend ingestion of incoming sensor messages.

### 🧠 AI-Assisted Interpretation
- Interprets sensor readings and detected conditions.
- Provides contextual explanations of system events.
- Supports human understanding of potentially unsafe situations.
- Complements rather than replaces deterministic safety checks.

### 🛡️ Deterministic Safety Engine
- Evaluates sensor readings against configured safety conditions.
- Applies predictable rule-based checks to hazardous readings.
- Keeps safety decisions separate from probabilistic AI interpretation.
- Helps reduce dependence on AI output for critical alerts.

### 📊 Monitoring Dashboard
- Presents current sensor readings and system status.
- Displays detected events and safety alerts.
- Supports monitoring of environmental and electrical parameters.
- Provides a consolidated view of the SmartSense system.

### 🗄️ Data Storage
- Uses SQLite for local application data storage.
- Maintains relevant sensor readings and event information for application use.

---

## 🏗️ System Architecture

The system follows a layered architecture:

```text
┌─────────────────────────────────────────────┐
│              HARDWARE LAYER                 │
│                                             │
│  ESP32 + DHT22 + PIR + LDR + MQ-2 + ACS712 │
└──────────────────────┬──────────────────────┘
                       │ Sensor telemetry
                       ▼
┌─────────────────────────────────────────────┐
│             MQTT COMMUNICATION              │
│                MQTT Broker                  │
└──────────────────────┬──────────────────────┘
                       │ MQTT messages
                       ▼
┌─────────────────────────────────────────────┐
│                BACKEND LAYER                │
│                  FastAPI                    │
│                                             │
│  Data Processing ──► Safety Rule Engine     │
│         │                    │              │
│         └────────► AI Interpretation        │
│                              │              │
│                       Event Handling        │
└──────────────────────┬──────────────────────┘
                       │
             ┌─────────┴─────────┐
             ▼                   ▼
┌──────────────────────┐  ┌───────────────────┐
│    SQLite Database   │  │ Monitoring        │
│                      │  │ Dashboard         │
└──────────────────────┘  └───────────────────┘
```

*The diagram represents the logical system flow. Exact deployment details may vary with the configured project environment.*

---

## 🔩 Hardware Components

| Component | Purpose |
|---|---|
| ESP32 Dev Module (ESP32-WROOM-32) | Main microcontroller and connectivity |
| DHT22 | Temperature and humidity measurement |
| PIR sensor | Motion detection |
| LDR | Ambient-light measurement |
| MQ-2 gas sensor | Gas/smoke-related sensing |
| ACS712 | Electrical current measurement |
| OLED display (if enabled in the build) | Local display of system information |

> **Note:** Confirm the final hardware configuration and pin assignments against the circuit used in your prototype before publishing or reproducing the system.

---

## 🛠️ Technology Stack

### Hardware and Firmware
- **ESP32-WROOM-32** – Microcontroller platform.
- **Arduino IDE / ESP32 Arduino Core** – Firmware development environment.
- **Sensor modules** – Environmental, motion, light, gas, and current sensing.

### Communication
- **MQTT** – Lightweight messaging protocol for telemetry.
- **EMQX** – MQTT broker used during integration/testing.

### Backend
- **Python** – Backend implementation language.
- **FastAPI** – API framework.
- **SQLite** – Database.
- **AI interpretation component** – Contextual analysis of sensor information.
- **Deterministic safety engine** – Rule-based hazard evaluation.

### Frontend
- **Monitoring dashboard** – Displays readings, system state, and alerts.
- Add the exact frontend framework and libraries used in your implementation here.

---

## 🚀 Getting Started

### Prerequisites

- Python 3.x
- Arduino IDE with ESP32 board support
- ESP32 USB drivers, if required by your computer
- An MQTT broker account or broker instance (for example, EMQX)
- Required sensor modules and ESP32 hardware
- Git (optional, for cloning the repository)

### 1. Clone the Repository

```bash
git clone <YOUR_REPOSITORY_URL>
cd <YOUR_PROJECT_DIRECTORY>
```

### 2. Set Up the Backend

Navigate to the backend directory used in your repository:

```bash
cd backend
```

Create and activate a virtual environment:

```bash
python -m venv venv
```

Windows:

```bash
venv\Scripts\activate
```

macOS / Linux:

```bash
source venv/bin/activate
```

Install dependencies if a `requirements.txt` file is present:

```bash
pip install -r requirements.txt
```

Configure the MQTT broker connection and any AI service settings using the environment-variable names defined by your code.

Start the FastAPI application using the entry point configured in your repository. For example, if the application exposes `app` from `main.py`:

```bash
uvicorn main:app --reload
```

Adjust this command if your backend entry point differs.

### 3. Configure the ESP32

1. Open the SmartSense firmware in Arduino IDE.
2. Select the correct ESP32 board, such as **ESP32 Dev Module**.
3. Configure the Wi-Fi and MQTT broker details required by the firmware.
4. Verify the sensor pin assignments against your circuit.
5. Connect the ESP32 and select the correct serial port.
6. Compile and upload the firmware.
7. Open Serial Monitor to inspect sensor readings and connection status.

**Important:** Do not commit Wi-Fi passwords, MQTT credentials, API keys, or other secrets to the repository.

### 4. Connect the MQTT Broker

- Configure the broker host, port, authentication, and TLS settings as required.
- Ensure the ESP32 publishes to the topic expected by the backend.
- Ensure the backend subscribes to the matching topic.
- Verify that telemetry is being received before testing dashboard behaviour.

Use the exact topic names and broker settings defined in your firmware and backend configuration.

### 5. Run the Dashboard

Start the frontend using the command and directory defined by your actual frontend project. For example, a Node.js frontend may use:

```bash
npm install
npm run dev
```

Open the local URL printed by the development server.

---

## 🔍 How SmartSense Works

1. **Sensing:** Sensors collect environmental, motion, light, gas, and electrical measurements.
2. **Data acquisition:** The ESP32 reads the connected sensors.
3. **Transmission:** Sensor telemetry is published through MQTT.
4. **Backend processing:** FastAPI receives and processes the incoming data.
5. **Safety evaluation:** The deterministic safety engine checks readings against configured conditions.
6. **AI interpretation:** The AI component provides additional context or an explanation of the detected situation.
7. **Storage and display:** Relevant data and events are stored, and the dashboard presents readings, status, and alerts.

---

## 🛡️ Safety Design Principle

SmartSense distinguishes between **safety evaluation** and **AI-assisted interpretation**.

- Deterministic rules are used for configured safety conditions.
- AI-generated interpretation is supplementary and may be uncertain.
- A probabilistic AI response should not be treated as the only basis for a critical safety action.
- Sensor calibration, threshold selection, hardware reliability, communication-failure handling, and physical testing remain important to overall system safety.

> SmartSense is a prototype/research system and should not be treated as a certified replacement for commercial smoke alarms, gas detectors, electrical protection devices, or other certified safety equipment.

---

## 🧪 Testing and Validation

| Test area | What to verify |
|---|---|
| Sensor readings | Values are received and represented correctly |
| MQTT communication | ESP32 publishes and backend receives telemetry |
| Backend processing | Incoming messages are parsed and handled |
| Safety rules | Configured conditions produce the expected safety state |
| AI interpretation | Explanations are relevant and do not override safety rules |
| Database | Required readings and events are stored correctly |
| Dashboard | Readings, events, and alerts are displayed correctly |
| Failure handling | Behaviour during sensor, network, or broker interruptions |

Record actual test conditions, observed results, and limitations when reporting experimental performance.

---

## 📁 Project Structure

The exact folder structure depends on the repository. A possible logical organization is:

```text
SmartSense/
│
├── firmware/
│   └── ESP32 firmware and sensor configuration
│
├── backend/
│   ├── API and application logic
│   ├── MQTT communication
│   ├── sensor data processing
│   ├── safety rule engine
│   ├── AI interpretation
│   └── database configuration
│
├── frontend/
│   └── monitoring dashboard
│
├── docs/
│   └── diagrams, documentation, and test results
│
└── README.md
```

This is an illustrative structure, not a claim about the exact folders in your repository. Update it to match the actual project files.

---

## 🔐 Configuration and Security

- Keep Wi-Fi credentials, MQTT passwords, and API keys out of source control.
- Use environment variables or a local configuration file excluded from Git.
- Restrict MQTT broker access with authentication and appropriate permissions.
- Use TLS where supported and configured.
- Validate incoming telemetry before processing it.
- Treat AI-generated content as untrusted input and keep safety decisions within the defined safety logic.

---

## 🚀 Future Enhancements

- More extensive hardware testing under controlled hazardous conditions.
- Sensor calibration and validation against reference instruments.
- Improved handling of network and MQTT disconnections.
- Historical trend visualization and event analytics.
- More robust alert delivery and acknowledgement workflows.
- Expanded evaluation of AI interpretation accuracy and uncertainty.
- Security hardening and deployment testing.

---

## 🤝 Contributing

1. Fork the repository.
2. Create a feature branch (`git checkout -b feature/YourFeature`).
3. Commit your changes (`git commit -m "Add YourFeature"`).
4. Push the branch (`git push origin feature/YourFeature`).
5. Open a Pull Request.

---



<div align="center">
  <h3>🏠 SmartSense – Making Homes Safer Through Intelligent Monitoring</h3>
  <p><em>IoT • Sensor Intelligence • AI-Assisted Interpretation • Rule-Based Safety</em></p>
</div>
