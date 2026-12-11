
#include <Arduino.h>

#define SWITCH_PIN 25
#define RED_LED 19
#define GREEN_LED 18
#define BUZZER 13

bool machineRunning = false;

void setup() {
  Serial.begin(115200);

  pinMode(SWITCH_PIN, INPUT_PULLUP);
  pinMode(RED_LED, OUTPUT);
  pinMode(GREEN_LED, OUTPUT);
  pinMode(BUZZER, OUTPUT);

  // Initial standby state
  digitalWrite(RED_LED, HIGH);
  digitalWrite(GREEN_LED, LOW);
  noTone(BUZZER);

  Serial.println("Machine in standby mode");
}

void loop() {

  // Contact switch: LOW = pressed, HIGH = released
  bool switchPressed = digitalRead(SWITCH_PIN) == LOW;

  if (switchPressed && !machineRunning) {

    delay(50); // Debounce

    if (digitalRead(SWITCH_PIN) == LOW) {

      machineRunning = true;

      digitalWrite(RED_LED, LOW);
      digitalWrite(GREEN_LED, HIGH);

      tone(BUZZER, 1000, 150);

      Serial.println("CARTRIDGE_INSERTED");
      Serial.println("SCANNING_STARTED");
    }
  }

  else if (!switchPressed) {

    bool wasRunning = machineRunning;
    machineRunning = false;

    digitalWrite(GREEN_LED, LOW);
    digitalWrite(RED_LED, HIGH);

    noTone(BUZZER);

    if (wasRunning) {
      Serial.println("CARTRIDGE_REMOVED");
      Serial.println("Machine in standby mode");
    }
  }
}
