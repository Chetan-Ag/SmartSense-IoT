import os

from dotenv import load_dotenv


load_dotenv()


# Hugging Face

HF_TOKEN = os.getenv("HF_TOKEN")

HF_MODEL = os.getenv(
    "HF_MODEL",
    "google/gemma-2-2b-it",
)


# MQTT

MQTT_HOST = os.getenv("MQTT_HOST")

MQTT_PORT = int(
    os.getenv("MQTT_PORT", "8883")
)

MQTT_USERNAME = os.getenv("MQTT_USERNAME")

MQTT_PASSWORD = os.getenv("MQTT_PASSWORD")

MQTT_CA_FILE = os.getenv("MQTT_CA_FILE")


# MQTT Topics

MQTT_SENSOR_TOPIC = os.getenv(
    "MQTT_SENSOR_TOPIC",
    "smartsense/sensors",
)

MQTT_COMMAND_TOPIC = os.getenv(
    "MQTT_COMMAND_TOPIC",
    "smartsense/commands",
)

MQTT_AI_TOPIC = os.getenv(
    "MQTT_AI_TOPIC",
    "smartsense/ai",
)

MQTT_CLIENT_ID = os.getenv(
    "MQTT_CLIENT_ID",
    "smartsense_python_backend"
)