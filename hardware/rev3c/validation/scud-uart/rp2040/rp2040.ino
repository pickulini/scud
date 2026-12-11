// Arduino-Pico core (Earle Philhower). Target: SCUD's bare RP2040.
#include <Arduino.h>

void setup() {
  Serial1.setTX(28);
  Serial1.setRX(29);
  Serial1.begin(115200);
}

void loop() {
  while (Serial1.available()) {
    const int request = Serial1.read();
    if (request >= 0x40 && request < 0x54) {
      Serial1.write(static_cast<uint8_t>(request ^ 0xA5));
    }
  }
  delay(1);
}
