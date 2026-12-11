#include <SPI.h>

constexpr int nfcCs = 7;
constexpr int radioCs = 17;
constexpr int noCs = -1;
SPISettings nfcSpi(1000000, MSBFIRST, SPI_MODE1);
SPISettings radioSpi(1000000, MSBFIRST, SPI_MODE0);

uint8_t readRegister(int cs, SPISettings settings, uint8_t command) {
  SPI.beginTransaction(settings);
  if (cs != noCs) digitalWrite(cs, LOW);
  uint8_t bytes[] = {command, 0x00};
  SPI.transfer(bytes, sizeof(bytes));
  if (cs != noCs) digitalWrite(cs, HIGH);
  SPI.endTransaction();
  return bytes[1];
}

bool check(const char *label, uint8_t value, uint8_t expected, bool reject = false) {
  if ((value == expected) != reject) return true;
  Serial.printf("SCUD SHARED SPI FAIL %s got=0x%02X %s=0x%02X\n",
                label, value, reject ? "forbidden" : "expected", expected);
  return false;
}

void setup() {
  Serial.begin(115200);
  pinMode(nfcCs, OUTPUT);
  pinMode(radioCs, OUTPUT);
  digitalWrite(nfcCs, HIGH);
  digitalWrite(radioCs, HIGH);
  SPI.begin(4, 6, 5, -1);
  delay(1000);

  for (int attempt = 1; attempt <= 20; ++attempt) {
    if (!check("ST ID", readRegister(nfcCs, nfcSpi, 0x7F), 0x28) ||
        !check("CC VERSION", readRegister(radioCs, radioSpi, 0xF1), 0x14) ||
        !check("CC PARTNUM", readRegister(radioCs, radioSpi, 0xF0), 0x00) ||
        !check("ST wrong CS", readRegister(radioCs, nfcSpi, 0x7F), 0x28, true) ||
        !check("CC wrong CS", readRegister(nfcCs, radioSpi, 0xF1), 0x14, true) ||
        !check("ST no CS", readRegister(noCs, nfcSpi, 0x7F), 0x28, true) ||
        !check("CC no CS", readRegister(noCs, radioSpi, 0xF1), 0x14, true)) {
      return;
    }
    Serial.printf("ROUND %d/20 OK: ST ID=28 CC PARTNUM=00 VERSION=14; CS isolation OK\n", attempt);
    delay(20);
  }
  Serial.println("SCUD SHARED SPI PASS");
}

void loop() {
  delay(100);
}
