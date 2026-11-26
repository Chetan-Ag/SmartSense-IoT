import os
import ssl
import uuid
import threading

import paho.mqtt.client as mqtt

from config.settings import (
    MQTT_HOST,
    MQTT_PORT,
    MQTT_USERNAME,
    MQTT_PASSWORD,
    MQTT_CA_FILE,
    MQTT_CLIENT_ID,
)


class MQTTClient:
    """
    Secure MQTT client for SmartSense.

    Connects to the EMQX broker using MQTT over TLS.
    """

    def __init__(self):

        # Create a unique Client ID for every connection.
        self.client_id = (
            f"{MQTT_CLIENT_ID}_{uuid.uuid4().hex[:8]}"
        )

        self.connected_event = threading.Event()
        self.connection_failed = False

        self.client = mqtt.Client(
            mqtt.CallbackAPIVersion.VERSION2,
            client_id=self.client_id,
            protocol=mqtt.MQTTv5,
        )

        # =========================
        # Authentication
        # =========================

        self.client.username_pw_set(
            MQTT_USERNAME,
            MQTT_PASSWORD,
        )

        # =========================
        # TLS / SSL
        # =========================

        ca_file = MQTT_CA_FILE

        if not os.path.isabs(ca_file):
            ca_file = os.path.join(
                os.getcwd(),
                ca_file,
            )

        if not os.path.exists(ca_file):
            raise FileNotFoundError(
                f"MQTT CA certificate not found: {ca_file}"
            )

        self.client.tls_set(
            ca_certs=ca_file,
            cert_reqs=ssl.CERT_REQUIRED,
            tls_version=ssl.PROTOCOL_TLS_CLIENT,
        )

        # =========================
        # Callbacks
        # =========================

        self.client.on_connect = self._on_connect
        self.client.on_disconnect = self._on_disconnect

    # =====================================================
    # CONNECT CALLBACK
    # =====================================================

    def _on_connect(
        self,
        client,
        userdata,
        flags,
        reason_code,
        properties=None,
    ):

        if reason_code == 0:

            print(
                f"MQTT connected. "
                f"Client ID: {self.client_id}"
            )

            print(
                f"MQTT broker: "
                f"{MQTT_HOST}:{MQTT_PORT}"
            )

            self.connection_failed = False
            self.connected_event.set()

        else:

            print(
                f"MQTT connection failed. "
                f"Reason: {reason_code}"
            )

            self.connection_failed = True
            self.connected_event.set()

    # =====================================================
    # DISCONNECT CALLBACK
    # =====================================================

    def _on_disconnect(
        self,
        client,
        userdata,
        disconnect_flags,
        reason_code,
        properties=None,
    ):

        print(
            f"MQTT disconnected. "
            f"Reason: {reason_code}"
        )

        self.connected_event.clear()

    # =====================================================
    # CONNECT
    # =====================================================

    def connect(self):

        print(
            f"Connecting to MQTT broker: "
            f"{MQTT_HOST}:{MQTT_PORT}"
        )

        self.connected_event.clear()
        self.connection_failed = False

        self.client.connect(
            MQTT_HOST,
            MQTT_PORT,
            keepalive=60,
        )

        self.client.loop_start()

        connected = self.connected_event.wait(
            timeout=10
        )

        if not connected:

            self.client.loop_stop()

            raise TimeoutError(
                "MQTT connection timed out after 10 seconds."
            )

        if self.connection_failed:

            self.client.loop_stop()

            raise ConnectionError(
                "MQTT broker rejected the connection."
            )

    # =====================================================
    # DISCONNECT
    # =====================================================

    def disconnect(self):

        try:

            if self.client.is_connected():

                self.client.disconnect()

        finally:

            self.client.loop_stop()
            self.connected_event.clear()