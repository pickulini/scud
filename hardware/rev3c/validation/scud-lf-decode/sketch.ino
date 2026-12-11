#ifdef Serial
#undef Serial
#endif
#include <Arduino.h>
#include <cstring>

constexpr uint8_t inputPin = 4;
constexpr size_t bitsPerFrame = 12;
constexpr uint32_t interFrameGapUs = 2000;
constexpr uint32_t shortMinUs = 90;
constexpr uint32_t shortMaxUs = 245;
constexpr uint32_t longMinUs = 255;
constexpr uint32_t longMaxUs = 440;
constexpr char expected[] = "101100100101";

struct Pulse {
  uint32_t widthUs;
  uint32_t gapUs;
};
constexpr uint8_t queueSize = 32;
volatile Pulse pulses[queueSize];
volatile uint8_t readIndex = 0;
volatile uint8_t writeIndex = 0;
volatile bool overflow = false;
uint32_t riseUs = 0;
uint32_t lastFallUs = 0;
bool haveRise = false;

void captureEdge() {
  const uint32_t now = micros();
  if (digitalRead(inputPin) == HIGH) {
    riseUs = now;
    haveRise = true;
    return;
  }
  if (!haveRise) return;
  haveRise = false;

  const uint8_t next = (writeIndex + 1) % queueSize;
  if (next == readIndex) {
    overflow = true;
    return;
  }
  pulses[writeIndex].widthUs = now - riseUs;
  pulses[writeIndex].gapUs = riseUs - lastFallUs;
  lastFallUs = now;
  writeIndex = next;
}

char classify(uint32_t widthUs) {
  if (widthUs >= shortMinUs && widthUs <= shortMaxUs) return '0';
  if (widthUs >= longMinUs && widthUs <= longMaxUs) return '1';
  return '?';
}

char decoded[bitsPerFrame + 1] = {};
size_t count = 0;
unsigned frame = 0;
bool finished = false;

void fail(const char *reason) {
  Serial1.printf("SCUD LF DECODE FAIL: %s\n", reason);
  finished = true;
}

void setup() {
  Serial1.setTX(0);
  Serial1.setRX(1);
  Serial1.begin(115200);
  pinMode(inputPin, INPUT_PULLDOWN);
  attachInterrupt(digitalPinToInterrupt(inputPin), captureEdge, CHANGE);
  Serial1.println("SCUD LF GPIO4 READY");
}

void loop() {
  if (finished) {
    delay(1);
    return;
  }
  if (overflow || millis() > 2000) {
    fail(overflow ? "edge queue overflow" : "missing pulses");
    return;
  }
  noInterrupts();
  const bool available = readIndex != writeIndex;
  Pulse pulse = {};
  if (available) {
    pulse.widthUs = pulses[readIndex].widthUs;
    pulse.gapUs = pulses[readIndex].gapUs;
    readIndex = (readIndex + 1) % queueSize;
  }
  interrupts();
  if (!available) {
    delay(1);
    return;
  }

  if (count && pulse.gapUs > interFrameGapUs) {
    fail("incomplete frame");
    return;
  }
  if (frame && !count && pulse.gapUs <= interFrameGapUs) {
    fail("missing inter-frame gap");
    return;
  }
  const char bit = classify(pulse.widthUs);
  Serial1.printf("FRAME %u BIT %u WIDTH %lu us => %c\n", frame + 1,
                 unsigned(count + 1), (unsigned long)pulse.widthUs, bit);
  if (bit == '?') {
    fail("pulse outside timing windows");
    return;
  }
  decoded[count++] = bit;
  if (count == bitsPerFrame) {
    Serial1.printf("FRAME %u DECODED %s\n", frame + 1, decoded);
    if (std::strcmp(decoded, expected) != 0) {
      fail("unexpected bit sequence");
      return;
    }
    count = 0;
    ++frame;
    if (frame == 2) {
      Serial1.println("SCUD LF DECODE PASS 24/24 GPIO4");
      finished = true;
    }
  }
}
