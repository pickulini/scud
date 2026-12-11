#include <SPI.h>

constexpr int sckPin = 4;
constexpr int mosiPin = 5;
constexpr int misoPin = 6;
constexpr int nfcSelect = 7;
constexpr int ccSelect = 17;
SPISettings settings(1000000, MSBFIRST, SPI_MODE1);

uint8_t readIdentity() {
  SPI.beginTransaction(settings);
  digitalWrite(nfcSelect, LOW);
  uint8_t frame[] = {0x7f, 0x00};
  SPI.transfer(frame, sizeof(frame));
  digitalWrite(nfcSelect, HIGH);
  SPI.endTransaction();
  return frame[1];
}

void setup() {
  Serial.begin(115200);
  pinMode(nfcSelect, OUTPUT);
  digitalWrite(nfcSelect, HIGH);
  pinMode(ccSelect, OUTPUT);
  digitalWrite(ccSelect, HIGH);
  SPI.begin(sckPin, misoPin, mosiPin, -1);
  delay(1000);

  for (int attempt = 1; attempt <= 20; ++attempt) {
    const uint8_t identity = readIdentity();
    if ((identity & 0xf8) != 0x28) {
      Serial.printf("SCUD SPI FAIL %d/20 ID=0x%02X\n", attempt, identity);
      return;
    }
    Serial.printf("PASS %d/20 ID=0x%02X\n", attempt, identity);
    delay(20);
  }
  Serial.println("SCUD ST25 SPI PASS");
}

void loop() {
  delay(100);
}
