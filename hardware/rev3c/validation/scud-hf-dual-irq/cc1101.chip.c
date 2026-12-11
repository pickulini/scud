#include "velxio-chip.h"
#include <stdbool.h>

static vx_spi bus;
static vx_pin event_pin;
static bool pending;
static uint8_t exchange_buffer[2];
static unsigned offset;
static uint8_t command;

static uint8_t exchange(void *context, uint8_t mosi) {
  (void)context;
  if (offset++ == 0) {
    command = mosi;
    return 0;
  }
  if (offset != 2) return 0;
  switch (command) {
    case 0xF0: return 0x00;
    case 0xF1: return 0x14;
    case 0xFB: return pending ? 1 : 0;  // RXBYTES
    case 0xBF:
      if (!pending) return 0;
      pending = false;
      vx_pin_write(event_pin, 0);
      return 0xA6;  // Synthetic RX FIFO byte
    default: return 0;
  }
}

static void select_changed(void *context, vx_pin pin, int high) {
  (void)context;
  (void)pin;
  if (high) {
    vx_spi_stop(bus);
  } else {
    offset = 0;
    vx_spi_start(bus, exchange_buffer, sizeof(exchange_buffer));
  }
}

static void inject(void *context, vx_pin pin, int high) {
  (void)context;
  (void)pin;
  if (high) {
    pending = true;
    vx_pin_write(event_pin, 1);
  }
}

void chip_setup(void) {
  vx_pin trigger = vx_pin_register("INJECT", VX_INPUT_PULLDOWN);
  vx_pin_watch(trigger, VX_EDGE_RISING, inject, 0);
  event_pin = vx_pin_register("GDO0", VX_OUTPUT_LOW);
  vx_pin select = vx_pin_register("CSN", VX_INPUT_PULLUP);
  vx_spi_config config = {
    .sck = vx_pin_register("SCLK", VX_INPUT),
    .mosi = vx_pin_register("MOSI", VX_INPUT),
    .miso = vx_pin_register("MISO", VX_INPUT),
    .cs = select,
    .mode = 0,
    .on_exchange = exchange,
  };
  bus = vx_spi_attach(&config);
  vx_pin_watch(select, VX_EDGE_BOTH, select_changed, 0);
}
