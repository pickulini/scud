#include "velxio-chip.h"

static vx_spi bus;
static vx_pin event_pin;
static uint8_t exchange_buffer[2];
static unsigned offset;
static uint8_t command;

static uint8_t exchange(void *context, uint8_t mosi) {
  (void)context;
  if (offset++ == 0) {
    command = mosi;
    return 0;
  }
  return offset == 2 && command == 0x7f ? 0x28 : 0;
}

static void select_changed(void *context, vx_pin pin, int high) {
  (void)context;
  (void)pin;
  if (high) {
    vx_spi_stop(bus);
    // Test harness: inject an event after the selected ID read completes.
    if (offset == 2 && command == 0x7f) vx_pin_write(event_pin, 1);
  } else {
    vx_pin_write(event_pin, 0);
    offset = 0;
    vx_spi_start(bus, exchange_buffer, sizeof(exchange_buffer));
  }
}

void chip_setup(void) {
  event_pin = vx_pin_register("IRQ", VX_OUTPUT_LOW);
  vx_pin select = vx_pin_register("BSS", VX_INPUT_PULLUP);
  vx_spi_config config = {
    .sck = vx_pin_register("SCLK", VX_INPUT),
    .mosi = vx_pin_register("MOSI", VX_INPUT),
    .miso = vx_pin_register("MISO", VX_INPUT),
    .cs = select,
    .mode = 1,
    .on_exchange = exchange,
  };
  bus = vx_spi_attach(&config);
  vx_pin_watch(select, VX_EDGE_BOTH, select_changed, 0);
}
