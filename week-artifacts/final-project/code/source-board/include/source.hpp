// source.hpp: makes the source board the leader of the array. Generates SYNC + CMD for both
// modules (they run array24_ui.py's follower, see final-project/code/array-tests).
//
// The link, per 25 us carrier period (same as the old Pico leader):
//   SYNC  40 kHz square, rising edge starts the period, high for the first half
//   CMD   8 bits MSB first, 3.125 us each, bit 7 starts on the SYNC rising edge
//         -90..90      = steering angle (int8), played that period
//         0x61..0x70   = brake + "peak pulse width w = 1..16, flat array"
//         0x81..0x90   = brake + "peak pulse width w = 1..16, hann taper"
//
// I2S does this in hardware: 40 kHz sample rate, 16-bit stereo, MSB-aligned, so
//   WS   = SYNC: a 40 kHz 50 % square (high for the left slot, ws_pol = true)
//   DOUT = CMD:  32 bits per period, each CMD bit repeated 4 times (1.28 MHz bit clock)
// BCLK isn't needed by the modules so it isn't routed to a pin. A task keeps a GATE_LEN
// period loop flowing into the I2S DMA: half a tone period at the angle, half braked with
// the volume code, so the modules hear the tone and learn volume/apod from the same stream.
#pragma once
#include <driver/i2s_std.h>
#include <freertos/FreeRTOS.h>
#include <freertos/task.h>

const int PIN_CMD  = D0;      // GPIO1 -> modules' GP27
const int PIN_SYNC = D1;      // GPIO2 -> modules' GP28

const int CARRIER  = 40000;
const int GATE_LEN = 400;     // periods in the loop (10 ms); tones must divide it evenly
const uint8_t VOL_CODE_BASE  = 0x60;
const uint8_t APOD_CODE_BASE = 0x80;

// what the UI wants the array to do
struct ArrayState {
  bool on = false;
  int theta = 0;          // steering angle, degrees, -90..90
  int toneHz = 200;
  int w = 2;              // peak pulse width 1..16 (volume); 2 = ~20 %, the old default
  bool apod = true;       // hann taper on/off
};
ArrayState want;

// tone f fits the loop if 40 kHz / (2 f) is a whole number of periods that divides GATE_LEN:
// 100, 200, 400, 500, 800, 1000, 2000 Hz ...
bool toneOk(int f) {
  return f > 0 && CARRIER % (2 * f) == 0 && GATE_LEN % (CARRIER / f) == 0;
}

// volume % (40 kHz carrier amplitude) for a pulse width, same formula as the pico
int widthToPct(int w) { return (int)lroundf(100.0f * sinf((float)M_PI * w / 32.0f)); }

namespace src_ {
i2s_chan_handle_t tx;
uint16_t bufs[2][GATE_LEN * 2];           // double buffer: one playing, one being rebuilt
volatile int live = 0;                    // which one the task streams

uint16_t spread(uint8_t nib) {            // 4 bits -> 16 bits, each bit 4 times, MSB first
  uint16_t out = 0;
  for (int i = 3; i >= 0; i--) out = (out << 4) | (((nib >> i) & 1) ? 0xF : 0x0);
  return out;
}

void fill(uint16_t* buf, int n, uint8_t code) {
  uint16_t l = spread(code >> 4), r = spread(code & 0xF);
  for (int i = 0; i < n; i++) { buf[2 * i] = l; buf[2 * i + 1] = r; }
}

void pump(void*) {                        // keeps the i2s dma fed forever
  size_t done;
  for (;;) i2s_channel_write(tx, bufs[live], sizeof(bufs[0]), &done, portMAX_DELAY);
}
}

// rebuild the loop from `want`; call after changing it. cheap (400 periods), so fine to call
// on every drag event. the new loop starts at the next buffer boundary (<= 10 ms).
void sourceChanged() {
  using namespace src_;
  int th = want.theta < -90 ? -90 : want.theta > 90 ? 90 : want.theta;
  int w = want.w < 1 ? 1 : want.w > 16 ? 16 : want.w;
  uint8_t off = (want.apod ? APOD_CODE_BASE : VOL_CODE_BASE) + w;
  uint8_t on = want.on ? (uint8_t)(int8_t)th : off;
  int half = toneOk(want.toneHz) ? CARRIER / (2 * want.toneHz) : GATE_LEN / 2;
  uint16_t* b = bufs[1 - live];
  for (int p = 0; p < GATE_LEN; p += half) fill(b + 2 * p, half, (p / half) % 2 ? off : on);
  live = 1 - live;
}

void sourceBegin() {
  using namespace src_;
  i2s_chan_config_t chan = I2S_CHANNEL_DEFAULT_CONFIG(I2S_NUM_0, I2S_ROLE_MASTER);
  chan.dma_desc_num = 4;
  chan.dma_frame_num = 200;               // 5 ms per dma buffer
  ESP_ERROR_CHECK(i2s_new_channel(&chan, &tx, nullptr));

  i2s_std_config_t std = {
    .clk_cfg = I2S_STD_CLK_DEFAULT_CONFIG(CARRIER),
    .slot_cfg = I2S_STD_MSB_SLOT_DEFAULT_CONFIG(I2S_DATA_BIT_WIDTH_16BIT, I2S_SLOT_MODE_STEREO),
    .gpio_cfg = {
      .mclk = I2S_GPIO_UNUSED,
      .bclk = I2S_GPIO_UNUSED,
      .ws = (gpio_num_t)PIN_SYNC,
      .dout = (gpio_num_t)PIN_CMD,
      .din = I2S_GPIO_UNUSED,
      .invert_flags = {false, false, false},
    },
  };
  std.slot_cfg.ws_pol = true;             // SYNC high during the first (left) slot = bits 7..4
  ESP_ERROR_CHECK(i2s_channel_init_std_mode(tx, &std));

  live = 0;
  sourceChanged();                        // fills bufs[1], makes it live
  memcpy(bufs[0], bufs[1], sizeof(bufs[0]));
  size_t loaded;                          // preload so the first periods aren't zeros
  i2s_channel_preload_data(tx, bufs[live], sizeof(bufs[0]), &loaded);
  ESP_ERROR_CHECK(i2s_channel_enable(tx));
  xTaskCreatePinnedToCore(pump, "cmd-pump", 3072, nullptr, configMAX_PRIORITIES - 2, nullptr, 0);
}
