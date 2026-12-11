#include <SPI.h>

constexpr int stCs = 7;
constexpr int ccCs = 17;
constexpr int stIrq = 15;
constexpr int ccGdo0 = 18;

volatile uint32_t stEvents = 0;
volatile uint32_t ccEvents = 0;

void ARDUINO_ISR_ATTR onStInterrupt() { ++stEvents; }
void ARDUINO_ISR_ATTR onCcInterrupt() { ++ccEvents; }

uint8_t triggerEvent(int cs, uint8_t mode, uint8_t command) {
  SPI.beginTransaction(SPISettings(1000000, MSBFIRST, mode));
  digitalWrite(cs, LOW);
  uint8_t bytes[] = {command, 0x00};
  SPI.transfer(bytes, sizeof(bytes));
  digitalWrite(cs, HIGH);
  SPI.endTransaction();
  return bytes[1];
}

bool checkEvent(bool fromSt, int round) {
  const uint32_t beforeSt = stEvents;
  const uint32_t beforeCc = ccEvents;
  const uint8_t reply = fromSt ? triggerEvent(stCs, SPI_MODE1, 0x7F)
                               : triggerEvent(ccCs, SPI_MODE0, 0xF1);
  delay(40);
  const uint32_t stDelta = stEvents - beforeSt;
  const uint32_t ccDelta = ccEvents - beforeCc;
  const bool correct = reply == (fromSt ? 0x28 : 0x14) &&
                       stDelta == (fromSt ? 1u : 0u) &&
                       ccDelta == (fromSt ? 0u : 1u);
  Serial.printf("%s round %d source=%s reply=0x%02X GPIO15 +%lu GPIO18 +%lu\n",
                correct ? "OK" : "FAIL", round, fromSt ? "ST" : "CC",
                reply, (unsigned long)stDelta, (unsigned long)ccDelta);
  return correct;
}

void setup() {
  Serial.begin(115200);
  pinMode(stCs, OUTPUT);
  pinMode(ccCs, OUTPUT);
  digitalWrite(stCs, HIGH);
  digitalWrite(ccCs, HIGH);
  pinMode(stIrq, INPUT_PULLDOWN);
  pinMode(ccGdo0, INPUT_PULLDOWN);
  SPI.begin(4, 6, 5, -1);
  delay(1000);

  attachInterrupt(digitalPinToInterrupt(stIrq), onStInterrupt, RISING);
  attachInterrupt(digitalPinToInterrupt(ccGdo0), onCcInterrupt, RISING);
  delay(40);
  if (stEvents != 0 || ccEvents != 0) {
    Serial.println("SCUD HF IRQ FAIL during idle");
    return;
  }

  for (int round = 1; round <= 20; ++round) {
    const bool stFirst = (round % 2) != 0;
    if (!checkEvent(stFirst, round) || !checkEvent(!stFirst, round)) {
      Serial.println("SCUD HF IRQ FAIL");
      return;
    }
  }
  delay(40);
  if (stEvents != 20 || ccEvents != 20) {
    Serial.println("SCUD HF IRQ FAIL unexpected extra event");
    return;
  }
  Serial.println("SCUD HF IRQ PASS GPIO15=20 GPIO18=20");
}

void loop() { delay(100); }
