#include <WiFi.h>
#include <HTTPClient.h>

#define MQ135_PIN 34
#define WINDOW_PIN 27
#define BUZZER_PIN 26

const char* ssid = "TP-Link_4B8C";
const char* password = "94140361";
String serverURL = "http://192.168.0.101:5000/data";

int threshold = 200;

unsigned long alarmStartTime = 0;
unsigned long lastBeepTime = 0;
unsigned long lastContinuousBeepTime = 0;
unsigned long lastDebugTime = 0;

bool alarmStarted = false;
bool continuousMode = false;
bool buzzerState = false;  

void setup() {
  Serial.begin(115200);

  pinMode(MQ135_PIN, INPUT);
  pinMode(WINDOW_PIN, INPUT_PULLUP);
  pinMode(BUZZER_PIN, OUTPUT);
  
  digitalWrite(BUZZER_PIN, HIGH);

  WiFi.begin(ssid, password);
  Serial.print("Connecting");

  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }

  Serial.println("\nConnected!");
  Serial.println(WiFi.localIP());
}

void loop() {
  int airValue = analogRead(MQ135_PIN);
  bool windowClosed = (digitalRead(WINDOW_PIN) == LOW);

  bool airBad = (airValue >= threshold);
  bool condition = (airBad && windowClosed);

  if (millis() - lastDebugTime >= 2000) {
    lastDebugTime = millis();
    Serial.print("Air: ");
    Serial.print(airValue);
    Serial.print(" | Window: ");
    Serial.print(windowClosed ? "CLOSED" : "OPEN");
    Serial.print(" | Air Bad: ");
    Serial.print(airBad);
    Serial.print(" | Alarm: ");
    Serial.print(alarmStarted);
    Serial.print(" | Continuous: ");
    Serial.println(continuousMode);
  }

  if (condition) {
    if (!alarmStarted) {
      alarmStarted = true;
      alarmStartTime = millis();
      lastBeepTime = millis();
      continuousMode = false;
      Serial.println("*** ALARM STARTED - bad air & window closed! ***");
    }
    
    if (!continuousMode && (millis() - alarmStartTime >= 30000)) {
      continuousMode = true;
      Serial.println("*** 30 seconds passed - CONTINUOUS ALARM MODE! ***");
    }
    
    if (!continuousMode) {
      if (millis() - lastBeepTime >= 5000) {
        beepShort();
        lastBeepTime = millis();
        Serial.println("BEEP!");
      }
    } else {
      beepContinuous();
    }
  } else {
    if (alarmStarted) {
      Serial.println(">>> Alarm reset (air good OR window opened) <<<");
      resetAlarm();
    }
  }

  sendData(airValue, windowClosed);
  delay(100);
}

void beepShort() {
  digitalWrite(BUZZER_PIN, LOW);  
  delay(200);                     
  digitalWrite(BUZZER_PIN, HIGH);  
}

void beepContinuous() {
  unsigned long currentTime = millis();
  
  if (currentTime - lastContinuousBeepTime >= 500) {
    if (buzzerState) {
      digitalWrite(BUZZER_PIN, HIGH); 
      buzzerState = false;
    } else {
      digitalWrite(BUZZER_PIN, LOW);  
      buzzerState = true;
    }
    lastContinuousBeepTime = currentTime;
  }
}

void resetAlarm() {
  alarmStarted = false;
  continuousMode = false;
  digitalWrite(BUZZER_PIN, HIGH); 
  buzzerState = false;
  Serial.println("Alarm reset, buzzer stopped");
}

void sendData(int air, bool windowClosed) {
  if (WiFi.status() == WL_CONNECTED) {
    HTTPClient http;
    String url = serverURL + "?air=" + String(air)
                 + "&window=" + String(windowClosed);
    http.begin(url);
    http.GET();
    http.end();
  }
}