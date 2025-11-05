#include <Arduino.h>

#include <WiFi.h>
#include <WebSocketsClient.h>
#include <ArduinoJson.h>

#include "config.h" // contains ssid, password, host, port

#include <Wire.h>
#include <MFRC522.h>
#include <SPI.h>

#include <Adafruit_GFX.h>
#include <Adafruit_SH1106.h>
#include <Fonts/FreeMono9pt7b.h>

// setup OLED pins
#define OLED_SDA 21
#define OLED_SCL 22

// define I2C address
#define OLED_ADDR 0x3C

// create OLED instance
Adafruit_SH1106 display;

// setup MFRC522 pins
#define SS_PIN 15
#define RST_PIN 5

// setup led pins
#define GREEN_LED_PIN 13
#define YELLOW_LED_PIN 27
#define RED_LED_PIN 26

// create MFRC522 instance
MFRC522 mfrc522(SS_PIN, RST_PIN);

// WiFi and WebSocket configuration
WiFiClient wifiClient;
WebSocketsClient webSocket;

// string to hold the UID of the card
String cardUID;

// JSON document for WebSocket messages
StaticJsonDocument<200> doc;
String jsonString;

/**
 * @brief Helper function to display string (message) on OLED
 *
 * @param message
 */
void displayMessage(String message, int x, int y, int textSize) {
    // clear the display
    display.clearDisplay();
    // set text size
    display.setTextSize(textSize);
    // set cursor position
    display.setCursor(x, y);
    // print the message
    display.println(message);
    // display the message
    display.display();
}

/**
 * @brief Helper function to convert byte array to string
 *
 * @param buffer
 * @param bufferSize
 * @return String
 */
String get_byte_array(byte *buffer, byte bufferSize) {
    String data;

    for (byte i = 0; i < bufferSize; i++) {
        data += String(buffer[i], HEX);
    }

    return data;
}

void webSocketEvent(WStype_t type, uint8_t * payload, size_t length) {
    switch(type) {
        case WStype_DISCONNECTED:
            Serial.println("[WebSocket] Disconnected");
            break;

        case WStype_CONNECTED:
            Serial.println("[WebSocket] Connected to server");

            // create a JSON object and serialize it to string
            doc["message"] = "Hello world!";
            doc["status"] = "connected";

            // serialize JSON to string
            serializeJson(doc, jsonString);

            // send JSON string to server
            webSocket.sendTXT(jsonString);
            break;

        case WStype_TEXT:
            Serial.printf("[WebSocket] Received: %s\n", payload);
            displayMessage(String((char *)payload), 0, 10, 1);
            break;

        case WStype_ERROR:
            Serial.println("[WebSocket] Error");
            break;

        default:
            break;
    }
}

/**
 * @brief Helper function to initialize the OLED display
 */
void initOLED() {
    display.begin(SH1106_SWITCHCAPVCC, OLED_ADDR);
    display.clearDisplay();
    display.setFont(&FreeMono9pt7b);
    display.setTextSize(1);
    display.setTextColor(WHITE);
    display.setCursor(0, 10);
    display.println("RFID Reader");
    display.display();
}


void setup() {
    Serial.begin(115200);

    // initialize SPI
    SPI.begin();

    // initialize MFRC522
    mfrc522.PCD_Init();

    // setup led pins
    pinMode(GREEN_LED_PIN, OUTPUT);
    pinMode(YELLOW_LED_PIN, OUTPUT);
    pinMode(RED_LED_PIN, OUTPUT);

    digitalWrite(GREEN_LED_PIN, LOW);
    digitalWrite(YELLOW_LED_PIN, LOW);
    digitalWrite(RED_LED_PIN, HIGH);

    // initialize OLED
    initOLED();

    Serial.printf("Connecting to WiFi: %s\n", ssid);
    WiFi.begin(ssid, password);
    while (WiFi.status() != WL_CONNECTED) {
        delay(500);
        Serial.print(".");
    }

    Serial.println("\nWiFi connected!");
    Serial.print("IP: ");
    Serial.println(WiFi.localIP());

    // Connect to the WebSocket server
    webSocket.beginSSL(host, port, "/");
    webSocket.onEvent(webSocketEvent);
    webSocket.setReconnectInterval(1000); // Reconnect every 5 seconds if connection fails

    Serial.println("Place your card near the reader...");
    Serial.println();
}

void loop() {
    webSocket.loop();

    // set the LEDs to default state
    digitalWrite(GREEN_LED_PIN, LOW);
    digitalWrite(YELLOW_LED_PIN, LOW);
    digitalWrite(RED_LED_PIN, HIGH);

    // look for new cards
    if (!mfrc522.PICC_IsNewCardPresent()) {
        return;
    }

    // select one of the cards
    if (!mfrc522.PICC_ReadCardSerial()) {
        return;
    }

    // convert the new card UID to String
    String newCardUID = get_byte_array(mfrc522.uid.uidByte, mfrc522.uid.size);

    // if new card UID is different then current card UID
    if (newCardUID != cardUID) {
        // set the new card UID
        cardUID = newCardUID;

        // display the new card UID on OLED
        // displayMessage("Card UID: \n" + cardUID, 0, 10, 1);

        // print the new card UID
        Serial.print("New card detected: ");
        Serial.println(cardUID);

        // switch the LEDs
        digitalWrite(GREEN_LED_PIN, HIGH);
        digitalWrite(RED_LED_PIN, LOW);

        // Create a JSON object to send the UID
        StaticJsonDocument<200> jsonDoc;
        jsonDoc["uid"] = cardUID;
        jsonDoc["order"] = 66;

        // Serialize the JSON object to a string
        String jsonString;
        serializeJson(jsonDoc, jsonString);

        // Send the JSON string to the WebSocket server
        webSocket.sendTXT(jsonString);

        Serial.println();
        Serial.println();
        Serial.println("Place your card near the reader...");
        Serial.println();
    }
}
