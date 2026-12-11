#ifdef Serial
#undef Serial
#endif
#include <Arduino.h>
#include "hardware/gpio.h"

// Absolute event times in us, rounded from the recorded ngspice edges.
// Each frame starts LOW and alternates rising and falling transitions.
constexpr uint32_t edges[] = {
    250036, 250374, 250697, 250863, 251353, 251671,
    252018, 252308, 252669, 252801, 253306, 253454,
    253966, 254267, 254617, 254755, 255249, 255409,
    255906, 256207, 256576, 256707, 257209, 257513,
    280042, 280373, 280706, 280861, 281363, 281670,
    282032, 282307, 282686, 282799, 283317, 283453,
    283977, 284264, 284630, 284752, 285258, 285407,
    285917, 286206, 286598, 286707, 287219, 287511
};

void setup() {
  gpio_init(5);
  gpio_set_dir(5, GPIO_OUT);
  gpio_put(5, false);
  const uint32_t epoch = micros();
  for (size_t edge = 0; edge < sizeof(edges)/sizeof(edges[0]); ++edge) {
    while (micros() - epoch < edges[edge]) {
      tight_loop_contents();
    }
    gpio_put(5, edge % 2 == 0);
  }
  Serial1.setTX(0);
  Serial1.setRX(1);
  Serial1.begin(115200);
  Serial1.println("NGSPICE REPLAY DONE 48 EDGES");
}

void loop() { delay(1); }
