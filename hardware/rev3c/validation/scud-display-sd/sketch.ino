#include <SPI.h>
#include <SD.h>

constexpr int lcdCs = 3;
constexpr int lcdDc = 45;
constexpr int lcdReset = 9;
constexpr int lcdBacklight = 10;
constexpr int sdCs = 40;
constexpr int sck = 1;
constexpr int mosi = 42;
constexpr int miso = 41;
SPISettings lcdSpi(4000000, MSBFIRST, SPI_MODE0);

void lcdWrite(uint8_t command, const uint8_t *data = nullptr, size_t count = 0) {
  SPI.beginTransaction(lcdSpi);
  digitalWrite(lcdCs, LOW);
  digitalWrite(lcdDc, LOW);
  SPI.transfer(command);
  digitalWrite(lcdDc, HIGH);
  for (size_t i = 0; i < count; ++i) SPI.transfer(data[i]);
  digitalWrite(lcdCs, HIGH);
  SPI.endTransaction();
}

void box(int x, int y, int width, int height, uint16_t color) {
  const int right = x + width - 1;
  const int bottom = y + height - 1;
  const uint8_t columns[] = {0, uint8_t(x), 0, uint8_t(right)};
  const uint8_t rows[] = {uint8_t(y >> 8), uint8_t(y), uint8_t(bottom >> 8), uint8_t(bottom)};
  lcdWrite(0x2A, columns, sizeof(columns));
  lcdWrite(0x2B, rows, sizeof(rows));
  SPI.beginTransaction(lcdSpi);
  digitalWrite(lcdCs, LOW);
  digitalWrite(lcdDc, LOW);
  SPI.transfer(0x2C);
  digitalWrite(lcdDc, HIGH);
  uint8_t pixels[240];
  for (int column = 0; column < width; ++column) {
    pixels[2 * column] = color >> 8;
    pixels[2 * column + 1] = color & 0xFF;
  }
  for (int row = 0; row < height; ++row) SPI.writeBytes(pixels, 2 * width);
  digitalWrite(lcdCs, HIGH);
  SPI.endTransaction();
}

void drawPattern() {
  const uint8_t rgb565 = 0x55;
  const uint8_t orientation = 0x00;
  lcdWrite(0x11); // Sleep out
  delay(120);
  lcdWrite(0x3A, &rgb565, 1);
  lcdWrite(0x36, &orientation, 1);
  lcdWrite(0x21); // Inversion required by the simulated IPS module
  lcdWrite(0x29); // Display on
  box(24, 50, 96, 80, 0xF800);
  box(120, 50, 96, 80, 0x07E0);
  box(24, 130, 96, 80, 0x001F);
  box(120, 130, 96, 80, 0xFFE0);
  Serial.println("SCUD LCD PATTERN SENT");
}

bool verifySd() {
  constexpr char path[] = "/scud-test.txt";
  constexpr char expected[] = "SCUD rev3c: shared SPI file test\n";
  if (!SD.begin(sdCs, SPI, 4000000)) {
    Serial.println("SCUD SD FAIL mount");
    return false;
  }
  File file = SD.open(path, FILE_WRITE);
  if (!file) {
    Serial.println("SCUD SD FAIL open for write");
    return false;
  }
  size_t written = file.write(reinterpret_cast<const uint8_t *>(expected), sizeof(expected) - 1);
  file.close();
  file = SD.open(path, FILE_READ);
  char received[sizeof(expected)] = {};
  if (!file || written != sizeof(expected) - 1 || file.size() != written ||
      file.read(reinterpret_cast<uint8_t *>(received), written) != written ||
      memcmp(expected, received, written) != 0) {
    Serial.println("SCUD SD FAIL compare");
    return false;
  }
  file.close();
  Serial.printf("SCUD SD PASS %s %u bytes: %s", path, (unsigned)written, received);
  return true;
}

void setup() {
  Serial.begin(115200);
  pinMode(lcdCs, OUTPUT);
  pinMode(sdCs, OUTPUT);
  pinMode(lcdDc, OUTPUT);
  pinMode(lcdReset, OUTPUT);
  pinMode(lcdBacklight, OUTPUT);
  digitalWrite(lcdCs, HIGH);
  digitalWrite(sdCs, HIGH);
  digitalWrite(lcdBacklight, HIGH);
  digitalWrite(lcdReset, LOW);
  delay(20);
  digitalWrite(lcdReset, HIGH);
  delay(120);
  SPI.begin(sck, miso, mosi, -1);

  drawPattern();
  if (verifySd()) {
    box(105, 115, 30, 30, 0xFFFF);
    Serial.println("SCUD LCD POST-SD MARKER SENT");
  }
}

void loop() { delay(100); }
