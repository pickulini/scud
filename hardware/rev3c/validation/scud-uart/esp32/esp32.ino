#include <Arduino.h>

HardwareSerial scudLink(1);
#define SCUD_WOKWI_BENCH 1
#if SCUD_WOKWI_BENCH
HardwareSerial virtualPeer(2);
#endif

constexpr int trials = 20;
int sequence = 0;
bool failed = false;

void setup() {
  Serial.begin(115200);
  scudLink.begin(115200, SERIAL_8N1, 39, 38);
#if SCUD_WOKWI_BENCH
  virtualPeer.begin(115200, SERIAL_8N1, 18, 17);
#endif
}

void loop() {
  if (failed || sequence == trials) {
    delay(100);
    return;
  }

  const uint8_t request = 0x40 + sequence;
  const uint32_t started = millis();
  bool requestSeen = !SCUD_WOKWI_BENCH;
  scudLink.write(request);

  while (millis() - started < 250) {
#if SCUD_WOKWI_BENCH
    if (virtualPeer.available()) {
      if (requestSeen || virtualPeer.read() != request) {
        break;
      }
      requestSeen = true;
      virtualPeer.write(request ^ 0xA5);
    }
#endif
    if (scudLink.available()) {
      if (!requestSeen || scudLink.read() != (request ^ 0xA5)) {
        break;
      }
      ++sequence;
      Serial.printf("PASS %d/%d\n", sequence, trials);
      if (sequence == trials) {
        Serial.println("SCUD UART BENCH PASS");
      }
      delay(20);
      return;
    }
    delay(1);
  }

  failed = true;
  Serial.printf("FAIL trial %d: %s\n", sequence + 1,
                requestSeen ? "return path" : "request path");
}
