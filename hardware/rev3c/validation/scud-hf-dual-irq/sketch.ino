#include <SPI.h>

constexpr int stCs = 7;
constexpr int ccCs = 17;
constexpr int stIrq = 15;
constexpr int ccGdo0 = 18;
constexpr int injectBoth = 2;  // Test fixture only, outside SCUD's HF interface

volatile uint32_t stEdges = 0;
volatile uint32_t ccEdges = 0;
void ARDUINO_ISR_ATTR stIsr() { ++stEdges; }
void ARDUINO_ISR_ATTR ccIsr() { ++ccEdges; }

uint8_t readSpi(int cs, uint8_t mode, uint8_t header) {
  SPI.beginTransaction(SPISettings(1000000, MSBFIRST, mode));
  digitalWrite(cs, LOW);
  uint8_t frame[] = {header, 0};
  SPI.transfer(frame, sizeof(frame));
  digitalWrite(cs, HIGH);
  SPI.endTransaction();
  return frame[1];
}

bool serviceSt() {
  const uint8_t status = readSpi(stCs, SPI_MODE1, 0x5A);
  delay(5);
  return status == 0x10 && digitalRead(stIrq) == LOW &&
         readSpi(stCs, SPI_MODE1, 0x5A) == 0;
}

bool serviceCc() {
  const uint8_t rxBytes = readSpi(ccCs, SPI_MODE0, 0xFB);
  const uint8_t payload = readSpi(ccCs, SPI_MODE0, 0xBF);
  delay(5);
  return rxBytes == 1 && payload == 0xA6 && digitalRead(ccGdo0) == LOW &&
         readSpi(ccCs, SPI_MODE0, 0xFB) == 0;
}

void setup() {
  Serial.begin(115200);
  pinMode(stCs, OUTPUT);
  pinMode(ccCs, OUTPUT);
  pinMode(injectBoth, OUTPUT);
  digitalWrite(stCs, HIGH);
  digitalWrite(ccCs, HIGH);
  digitalWrite(injectBoth, LOW);
  pinMode(stIrq, INPUT_PULLDOWN);
  pinMode(ccGdo0, INPUT_PULLDOWN);
  SPI.begin(4, 6, 5, -1);
  delay(1000);
  attachInterrupt(digitalPinToInterrupt(stIrq), stIsr, RISING);
  attachInterrupt(digitalPinToInterrupt(ccGdo0), ccIsr, RISING);

  for (uint32_t round = 1; round <= 20; ++round) {
    digitalWrite(injectBoth, HIGH);
    delay(25);
    if (stEdges != round || ccEdges != round ||
        !digitalRead(stIrq) || !digitalRead(ccGdo0)) {
      Serial.printf("DUAL IRQ FAIL round %lu before SPI: ST=%lu CC=%lu pins=%d/%d\n",
                    (unsigned long)round, (unsigned long)stEdges, (unsigned long)ccEdges,
                    digitalRead(stIrq), digitalRead(ccGdo0));
      return;
    }

    const bool stFirst = (round & 1) != 0;
    const bool serviced = stFirst
        ? serviceSt() && digitalRead(ccGdo0) && serviceCc()
        : serviceCc() && digitalRead(stIrq) && serviceSt();
    digitalWrite(injectBoth, LOW);
    delay(10);
    if (!serviced || stEdges != round || ccEdges != round ||
        digitalRead(stIrq) || digitalRead(ccGdo0)) {
      Serial.printf("DUAL IRQ FAIL round %lu during SPI service (%s first)\n",
                    (unsigned long)round, stFirst ? "ST" : "CC");
      return;
    }
    Serial.printf("DUAL IRQ %lu/20 OK: ST=0x10 CC RXBYTES=1 FIFO=0xA6 (%s first)\n",
                  (unsigned long)round, stFirst ? "ST" : "CC");
  }
  Serial.println("SCUD DUAL IRQ PASS ST=20 CC=20");
}

void loop() { delay(100); }
