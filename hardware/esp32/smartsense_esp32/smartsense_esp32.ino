#include <WiFi.h>
#include <WiFiClientSecure.h>
#include <PubSubClient.h>
#include <ArduinoJson.h>
#include <DHT.h>

// ============================================================
// SMARTSENSE ESP32
// Real Sensor + MQTT + Actuator Integration
// ============================================================


// ============================================================
// 1. Wi-Fi
// ============================================================

const char* WIFI_SSID = "CITAR-NW-BH";
const char* WIFI_PASSWORD = "CIT@R@98";


// ============================================================
// 2. EMQX
// ============================================================

const char* MQTT_HOST =
    "b69ef0d5.ala.asia-southeast1.emqxsl.com";

const int MQTT_PORT = 8883;

const char* MQTT_USERNAME =
    "smartsense_esp32";

const char* MQTT_PASSWORD =
    "@Chetan 001";


// ============================================================
// 3. MQTT Topics
// ============================================================

const char* SENSOR_TOPIC =
    "smartsense/sensors";

const char* COMMAND_TOPIC =
    "smartsense/commands";


// ============================================================
// 4. GPIO CONFIGURATION
// ============================================================

// DHT22
#define DHT_PIN 4
#define DHT_TYPE DHT22

// PIR
#define PIR_PIN 13

// MQ2 Gas Sensor
#define GAS_PIN 34

// LDR
#define LIGHT_PIN 35

// ACS712
#define CURRENT_PIN 32

// 4-Channel Relay
#define RELAY_1_PIN 18
#define RELAY_2_PIN 19
#define RELAY_3_PIN 25
#define RELAY_4_PIN 26


// ============================================================
// 5. Relay Configuration
// ============================================================
//
// Most relay modules are ACTIVE LOW.
// LOW  = relay ON
// HIGH = relay OFF
//

#define RELAY_ON LOW
#define RELAY_OFF HIGH


// ============================================================
// 6. ACS712 Configuration
// ============================================================
//
// Adjust sensitivity according to your ACS712 module.
//
// 5A  -> 0.185 V/A
// 20A -> 0.100 V/A
// 30A -> 0.066 V/A
//
// Change this if your module is different.
//

const float ACS712_SENSITIVITY = 0.100;


// ============================================================
// 7. Electrical Configuration
// ============================================================

const float MAINS_VOLTAGE = 230.0;


// ============================================================
// 8. Objects
// ============================================================

DHT dht(
    DHT_PIN,
    DHT_TYPE
);

WiFiClientSecure secureClient;

PubSubClient mqttClient(
    secureClient
);


// ============================================================
// 9. Timing
// ============================================================

unsigned long lastSensorPublish = 0;

const unsigned long SENSOR_INTERVAL =
    5000;


// ============================================================
// 10. Wi-Fi Connection
// ============================================================

void connectWiFi()
{
    if (
        WiFi.status() == WL_CONNECTED
    )
    {
        return;
    }

    Serial.println();
    Serial.println(
        "Connecting to Wi-Fi..."
    );

    WiFi.begin(
        WIFI_SSID,
        WIFI_PASSWORD
    );

    while (
        WiFi.status() != WL_CONNECTED
    )
    {
        delay(500);
        Serial.print(".");
    }

    Serial.println();
    Serial.println(
        "Wi-Fi connected."
    );

    Serial.print(
        "ESP32 IP: "
    );

    Serial.println(
        WiFi.localIP()
    );
}


// ============================================================
// 11. Relay Control
// ============================================================

void allRelaysOff()
{
    digitalWrite(
        RELAY_1_PIN,
        RELAY_OFF
    );

    digitalWrite(
        RELAY_2_PIN,
        RELAY_OFF
    );

    digitalWrite(
        RELAY_3_PIN,
        RELAY_OFF
    );

    digitalWrite(
        RELAY_4_PIN,
        RELAY_OFF
    );
}


void fanOn()
{
    digitalWrite(
        RELAY_1_PIN,
        RELAY_ON
    );

    Serial.println(
        "FAN -> ON"
    );
}


void fanOff()
{
    digitalWrite(
        RELAY_1_PIN,
        RELAY_OFF
    );

    Serial.println(
        "FAN -> OFF"
    );
}


void lightOn()
{
    digitalWrite(
        RELAY_2_PIN,
        RELAY_ON
    );

    Serial.println(
        "LIGHT -> ON"
    );
}


void lightOff()
{
    digitalWrite(
        RELAY_2_PIN,
        RELAY_OFF
    );

    Serial.println(
        "LIGHT -> OFF"
    );
}


void acOn()
{
    digitalWrite(
        RELAY_3_PIN,
        RELAY_ON
    );

    Serial.println(
        "AC -> ON"
    );
}


void acOff()
{
    digitalWrite(
        RELAY_3_PIN,
        RELAY_OFF
    );

    Serial.println(
        "AC -> OFF"
    );
}


void powerCutoff()
{
    allRelaysOff();

    Serial.println(
        "MAIN POWER / ALL RELAYS -> OFF"
    );
}


// ============================================================
// 12. MQTT Command Handler
// ============================================================

void mqttCallback(
    char* topic,
    byte* payload,
    unsigned int length
)
{
    Serial.println();
    Serial.println(
        "========================================"
    );

    Serial.println(
        "       MQTT COMMAND RECEIVED"
    );

    Serial.println(
        "========================================"
    );

    Serial.print(
        "Topic: "
    );

    Serial.println(
        topic
    );


    // --------------------------------------------------------
    // Convert payload
    // --------------------------------------------------------

    String message = "";

    for (
        unsigned int i = 0;
        i < length;
        i++
    )
    {
        message +=
            (char)payload[i];
    }

    Serial.println(
        "Payload:"
    );

    Serial.println(
        message
    );


    // --------------------------------------------------------
    // Parse JSON
    // --------------------------------------------------------

    JsonDocument document;

    DeserializationError error =
        deserializeJson(
            document,
            message
        );

    if (error)
    {
        Serial.print(
            "JSON parsing failed: "
        );

        Serial.println(
            error.c_str()
        );

        return;
    }


    // --------------------------------------------------------
    // Read command
    // --------------------------------------------------------

    const char* action =
        document["action"];

    const char* device =
        document["device"];

    const char* source =
        document["source"];

    const char* risk =
        document["risk"];


    if (
        action == nullptr
    )
    {
        Serial.println(
            "ERROR: action missing."
        );

        return;
    }


    Serial.println();
    Serial.println(
        "Command:"
    );

    Serial.print(
        "Action: "
    );

    Serial.println(
        action
    );

    Serial.print(
        "Device: "
    );

    Serial.println(
        device != nullptr
            ? device
            : "NONE"
    );

    Serial.print(
        "Source: "
    );

    Serial.println(
        source != nullptr
            ? source
            : "UNKNOWN"
    );

    Serial.print(
        "Risk: "
    );

    Serial.println(
        risk != nullptr
            ? risk
            : "UNKNOWN"
    );


    // ========================================================
    // ACTUATOR COMMANDS
    // ========================================================

    if (
        strcmp(
            action,
            "FAN_ON"
        ) == 0
    )
    {
        fanOn();
    }

    else if (
        strcmp(
            action,
            "FAN_OFF"
        ) == 0
    )
    {
        fanOff();
    }

    else if (
        strcmp(
            action,
            "LIGHT_ON"
        ) == 0
    )
    {
        lightOn();
    }

    else if (
        strcmp(
            action,
            "LIGHT_OFF"
        ) == 0
    )
    {
        lightOff();
    }

    else if (
        strcmp(
            action,
            "AC_ON"
        ) == 0
    )
    {
        acOn();
    }

    else if (
        strcmp(
            action,
            "AC_OFF"
        ) == 0
    )
    {
        acOff();
    }

    else if (
        strcmp(
            action,
            "POWER_CUTOFF"
        ) == 0
    )
    {
        powerCutoff();
    }

    else if (
        strcmp(
            action,
            "ALERT"
        ) == 0
    )
    {
        Serial.println(
            "SAFETY ALERT RECEIVED"
        );
    }

    else if (
        strcmp(
            action,
            "NONE"
        ) == 0
    )
    {
        Serial.println(
            "No actuator action."
        );
    }

    else
    {
        Serial.print(
            "Unknown action: "
        );

        Serial.println(
            action
        );
    }


    Serial.println(
        "========================================"
    );
}


// ============================================================
// 13. MQTT Connection
// ============================================================

void connectMQTT()
{
    while (
        !mqttClient.connected()
    )
    {
        Serial.println();
        Serial.println(
            "Connecting to MQTT broker..."
        );


        String clientID =
            "smartsense_esp32_" +
            String(
                (uint32_t)ESP.getEfuseMac(),
                HEX
            );


        if (
            mqttClient.connect(
                clientID.c_str(),
                MQTT_USERNAME,
                MQTT_PASSWORD
            )
        )
        {
            Serial.println(
                "MQTT connected."
            );

            Serial.print(
                "Client ID: "
            );

            Serial.println(
                clientID
            );


            Serial.print(
                "Broker: "
            );

            Serial.print(
                MQTT_HOST
            );

            Serial.print(":");

            Serial.println(
                MQTT_PORT
            );


            // ------------------------------------------------
            // Subscribe to actuator commands
            // ------------------------------------------------

            if (
                mqttClient.subscribe(
                    COMMAND_TOPIC,
                    1
                )
            )
            {
                Serial.print(
                    "Subscribed to: "
                );

                Serial.println(
                    COMMAND_TOPIC
                );
            }

            else
            {
                Serial.println(
                    "ERROR: Subscription failed."
                );
            }
        }

        else
        {
            Serial.print(
                "MQTT connection failed. State: "
            );

            Serial.println(
                mqttClient.state()
            );

            delay(5000);
        }
    }
}


// ============================================================
// 14. Read Current
// ============================================================

float readCurrent()
{
    const int samples = 100;

    long total = 0;

    for (
        int i = 0;
        i < samples;
        i++
    )
    {
        total +=
            analogRead(
                CURRENT_PIN
            );

        delayMicroseconds(100);
    }

    float averageADC =
        total / (float)samples;


    // ESP32 ADC:
    // 12-bit ADC = 0–4095
    // Approx. 3.3V reference

    float voltage =
        (averageADC / 4095.0) * 3.3;


    // ACS712 zero-current output
    // is approximately half supply.

    float zeroVoltage =
        1.65;


    float current =
        (voltage - zeroVoltage)
        / ACS712_SENSITIVITY;


    current =
        abs(current);


    // Remove tiny noise

    if (
        current < 0.08
    )
    {
        current = 0.0;
    }


    return current;
}


// ============================================================
// 15. Read and Publish Real Sensor Data
// ============================================================

void publishSensorData()
{
    // --------------------------------------------------------
    // DHT22
    // --------------------------------------------------------

    float temperature =
        dht.readTemperature();

    float humidity =
        dht.readHumidity();


    // --------------------------------------------------------
    // PIR
    // --------------------------------------------------------

    bool motion =
        digitalRead(
            PIR_PIN
        );


    // --------------------------------------------------------
    // Analog sensors
    // --------------------------------------------------------

    int light =
        analogRead(
            LIGHT_PIN
        );

    int gas =
        analogRead(
            GAS_PIN
        );


    // --------------------------------------------------------
    // Current
    // --------------------------------------------------------

    float current =
        readCurrent();


    // --------------------------------------------------------
    // Power
    // --------------------------------------------------------

    float power =
        current *
        MAINS_VOLTAGE;


    // --------------------------------------------------------
    // Handle DHT failure
    // --------------------------------------------------------

    if (
        isnan(temperature) ||
        isnan(humidity)
    )
    {
        Serial.println();
        Serial.println(
            "WARNING: DHT22 reading failed."
        );

        return;
    }


    // ========================================================
    // JSON
    // ========================================================

    JsonDocument document;

    document["temperature"] =
        temperature;

    document["humidity"] =
        humidity;

    document["motion"] =
        motion;

    document["light"] =
        light;

    document["gas"] =
        gas;

    document["current"] =
        current;

    document["power"] =
        power;


    String payload;

    serializeJson(
        document,
        payload
    );


    // ========================================================
    // MQTT Publish
    // ========================================================

    bool success =
        mqttClient.publish(
            SENSOR_TOPIC,
            payload.c_str(),
            true
        );


    if (success)
    {
        Serial.println();
        Serial.println(
            "========================================"
        );

        Serial.println(
            "       REAL SENSOR DATA"
        );

        Serial.println(
            "========================================"
        );

        Serial.print(
            "Temperature: "
        );

        Serial.print(
            temperature
        );

        Serial.println(
            " °C"
        );


        Serial.print(
            "Humidity: "
        );

        Serial.print(
            humidity
        );

        Serial.println(
            " %"
        );


        Serial.print(
            "Motion: "
        );

        Serial.println(
            motion
                ? "DETECTED"
                : "NONE"
        );


        Serial.print(
            "Light: "
        );

        Serial.println(
            light
        );


        Serial.print(
            "Gas: "
        );

        Serial.println(
            gas
        );


        Serial.print(
            "Current: "
        );

        Serial.print(
            current
        );

        Serial.println(
            " A"
        );


        Serial.print(
            "Power: "
        );

        Serial.print(
            power
        );

        Serial.println(
            " W"
        );


        Serial.println();
        Serial.println(
            "MQTT JSON:"
        );

        Serial.println(
            payload
        );

        Serial.println(
            "========================================"
        );
    }

    else
    {
        Serial.println(
            "ERROR: MQTT sensor publish failed."
        );
    }
}


// ============================================================
// 16. Setup
// ============================================================

void setup()
{
    Serial.begin(
        115200
    );

    delay(1000);


    Serial.println();
    Serial.println(
        "========================================"
    );

    Serial.println(
        "       SMARTSENSE ESP32"
    );

    Serial.println(
        "       REAL SENSOR MODE"
    );

    Serial.println(
        "========================================"
    );


    // --------------------------------------------------------
    // GPIO
    // --------------------------------------------------------

    pinMode(
        PIR_PIN,
        INPUT
    );


    pinMode(
        GAS_PIN,
        INPUT
    );


    pinMode(
        LIGHT_PIN,
        INPUT
    );


    pinMode(
        CURRENT_PIN,
        INPUT
    );


    pinMode(
        RELAY_1_PIN,
        OUTPUT
    );

    pinMode(
        RELAY_2_PIN,
        OUTPUT
    );

    pinMode(
        RELAY_3_PIN,
        OUTPUT
    );

    pinMode(
        RELAY_4_PIN,
        OUTPUT
    );


    // Safety: all relays OFF at startup

    allRelaysOff();


    // --------------------------------------------------------
    // DHT
    // --------------------------------------------------------

    dht.begin();


    // --------------------------------------------------------
    // Wi-Fi
    // --------------------------------------------------------

    connectWiFi();


    // --------------------------------------------------------
    // TLS
    // --------------------------------------------------------

    /*
       Development mode.

       MQTT traffic is encrypted with TLS, but the broker
       certificate is not verified yet.

       We will add the EMQX CA certificate before final
       deployment.
    */

    secureClient.setInsecure();


    // --------------------------------------------------------
    // MQTT
    // --------------------------------------------------------

    mqttClient.setServer(
        MQTT_HOST,
        MQTT_PORT
    );

    mqttClient.setCallback(
        mqttCallback
    );


    // --------------------------------------------------------
    // Connect
    // --------------------------------------------------------

    connectMQTT();


    Serial.println();
    Serial.println(
        "SmartSense ESP32 ready."
    );

    Serial.println(
        "Real sensors enabled."
    );

    Serial.println(
        "Buttons disabled."
    );

    Serial.println(
        "LED disabled."
    );

    Serial.println(
        "Waiting for sensor data and commands..."
    );
}


// ============================================================
// 17. Main Loop
// ============================================================

void loop()
{
    // --------------------------------------------------------
    // Wi-Fi
    // --------------------------------------------------------

    if (
        WiFi.status() != WL_CONNECTED
    )
    {
        connectWiFi();
    }


    // --------------------------------------------------------
    // MQTT
    // --------------------------------------------------------

    if (
        !mqttClient.connected()
    )
    {
        connectMQTT();
    }


    mqttClient.loop();


    // --------------------------------------------------------
    // Sensor publishing
    // --------------------------------------------------------

    if (
        millis() - lastSensorPublish
        >= SENSOR_INTERVAL
    )
    {
        lastSensorPublish =
            millis();

        publishSensorData();
    }
}