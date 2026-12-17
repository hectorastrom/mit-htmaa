// source.hpp: makes the source board the leader of the array. Generates SYNC + CMD for both
// modules (they run array24_ui.py's follower, see final-project/code/array-tests), and
// streams music: every .bin song on the sd card (music_to_bin.py --format u8), plus a Bach
// invention synthesized on the fly (bach.hpp).
//
// The link, per 25 us carrier period (same as the old Pico leader):
//   SYNC  40 kHz square, rising edge starts the period, high for the first half
//   CMD   8 bits MSB first, 3.125 us each, bit 7 starts on the SYNC rising edge
// Tone mode CMD:
//         -90..90      = steering angle (int8), played that period
//         0x61..0x70   = brake + "peak pulse width w = 1..16, flat array"
//         0x81..0x90   = brake + "peak pulse width w = 1..16, hann taper"
//         0x91         = brake + "far field (no focus)"
//         0x92..0xA5   = brake + "focus at depth i * 0.1 m, i = 1..20"
//         gate-off periods alternate the volume code and the depth code
// Music mode CMD: (slot << 6) | L, L = song level 0..63 (dac_table.py), slot = MUSIC_ANGLES
//         index. L = 0 is always sent as 0x00.
// Switching modes: send the marker (MUSIC_ENTER / MUSIC_EXIT) for MARKER_MS, then 0x80
// (brake in both modes) for SETTLE_MS while the picos rebuild their tables.
//
// I2S does this in hardware: 40 kHz sample rate, 16-bit stereo, MSB-aligned, so
//   WS   = SYNC: a 40 kHz 50 % square (high for the left slot, ws_pol = true)
//   DOUT = CMD:  32 bits per period, each CMD bit repeated 4 times (1.28 MHz bit clock)
// BCLK isn't needed by the modules so it isn't routed to a pin. A task on core 0 keeps the
// I2S DMA fed: in tone mode a GATE_LEN-period loop (half a tone period at the angle, half
// braked with the volume code), in music mode the song levels from a ram ring that loop()
// refills from the sd card (the sd shares the spi bus with the display, so only loop()
// ever touches it).
#pragma once
#include <SD.h>
#include <SPI.h>
#include <atomic>
#include <driver/i2s_std.h>
#include <freertos/FreeRTOS.h>
#include <freertos/task.h>
#include "bach.hpp"

const int PIN_CMD  = D0;      // GPIO1 -> modules' GP27
const int PIN_SYNC = D1;      // GPIO2 -> modules' GP28
const int PIN_SD_CS = 21;     // sd slot on the xiao sense expansion board (spi on D8/D9/D10)

const int CARRIER  = 40000;
const int GATE_LEN = 400;     // periods in the tone loop (10 ms); tones must divide it evenly
const uint8_t VOL_CODE_BASE  = 0x60;
const uint8_t APOD_CODE_BASE = 0x80;
const uint8_t DEPTH_CODE_BASE = 0x91;   // + depth index (must match array24_ui.py)
const int DEPTH_MAX = 20;               // index i -> i * DEPTH_STEP_M, 0 = far field
const float DEPTH_STEP_M = 0.1f;

// music (must match array24_ui.py)
// songs: every *.bin in the card's root, one level 0..63 per period. the display name is the
// file name with '_' -> ' ' (World_Hold_On.bin -> "World Hold On")
const int MAX_SONGS = 16;
const int MUSIC_ANGLES[4] = {-20, 0, 20, 40};
const uint8_t MUSIC_ENTER = 0x7E, MUSIC_EXIT = 0xC0, BRAKE_BOTH = 0x80;
const uint32_t MARKER_MS = 500;
const uint32_t SETTLE_MS = 4000;   // >= the picos' "tables rebuilt in N ms" print + margin
const uint32_t LOOP_GAP = CARRIER / 2;                 // 0.5 s of silence between repeats
// on-beam carrier amplitude of each level, copied from dac_table.py (LEVEL_E)
const float LEVEL_E[64] = {
  0.000000, 0.126330, 0.178911, 0.218889, 0.250620, 0.278385, 0.305684, 0.332634,
  0.355734, 0.374984, 0.397469, 0.415951, 0.434433, 0.452915, 0.467700, 0.485426,
  0.502962, 0.516991, 0.531020, 0.545049, 0.562139, 0.575276, 0.588413, 0.601550,
  0.614688, 0.627825, 0.640453, 0.652572, 0.664691, 0.673780, 0.685899, 0.698018,
  0.709853, 0.720837, 0.731821, 0.742805, 0.751043, 0.762027, 0.773010, 0.782754,
  0.792497, 0.802240, 0.811983, 0.821726, 0.831470, 0.841980, 0.850389, 0.858798,
  0.869308, 0.877717, 0.887166, 0.895907, 0.904649, 0.913390, 0.922131, 0.929390,
  0.937655, 0.947298, 0.955563, 0.962902, 0.970850, 0.978798, 0.987385, 0.995185};

// what the UI wants the array to do
enum SourceKind { SRC_TONE, SRC_BACH, SRC_SONG };
struct ArrayState {
  bool on = false;
  int theta = 0;          // steering angle, degrees, -90..90
  SourceKind kind = SRC_TONE;
  int toneHz = 200;       // for SRC_TONE
  int song = 0;           // for SRC_SONG: index into the sd song list
  int w = 2;              // peak pulse width 1..16 (volume); 2 = ~20 %, the old default
  bool apod = true;       // hann taper on/off (tones only)
  int depth = 0;          // focal depth index 0..DEPTH_MAX (0 = far field). music uses the
                          // depth set before the song started (no spare codes to send it)
};
ArrayState want;
bool musicMode() { return want.kind != SRC_TONE; }   // picos use the music tables

// tone f fits the loop if 40 kHz / (2 f) is a whole number of periods that divides GATE_LEN:
// 100, 200, 400, 500, 800, 1000, 2000 Hz ...
bool toneOk(int f) {
  return f > 0 && CARRIER % (2 * f) == 0 && GATE_LEN % (CARRIER / f) == 0;
}

// volume % (40 kHz carrier amplitude) for a pulse width, same formula as the pico
int widthToPct(int w) { return (int)lroundf(100.0f * sinf((float)M_PI * w / 32.0f)); }

int musicSlot(int theta) {    // nearest of the 4 music angles
  int best = 0;
  for (int s = 1; s < 4; s++)
    if (abs(MUSIC_ANGLES[s] - theta) < abs(MUSIC_ANGLES[best] - theta)) best = s;
  return best;
}

namespace src_ {
i2s_chan_handle_t tx;
const int CHUNK = 200;                    // periods per i2s write (5 ms)
uint16_t bufs[2][GATE_LEN * 2];           // tone loop, double buffered
volatile int live = 0;                    // which one the task streams
uint16_t chunk[CHUNK * 2];                // music / marker frames

// song ring: loop() writes (sd), the pump task reads. single producer, single consumer.
const uint32_t RING = 32768;              // periods, 0.8 s of slack for slow redraws
uint8_t ring[RING];
std::atomic<uint32_t> head{0}, tail{0};   // free-running counts
File song;
std::atomic<bool> songOk{false};          // at least one song found
const char* sdWhy = "SD not tried";
char songNames[MAX_SONGS][32], songPaths[MAX_SONGS][48];
int nSongs = 0, openSong = -1;            // which song `song` is (loop() only)
uint32_t songLen = 0, readPos = 0, gapLeft = 0;
std::atomic<uint32_t> flushTo{0};         // loop() -> pump: drop ring data before this
std::atomic<bool> flushReq{false};

std::atomic<bool> musicLive{false};       // picos are in music mode
std::atomic<bool> switching{false};       // a mode switch is in progress
std::atomic<uint32_t> underruns{0};
std::atomic<uint32_t> tonesChangedMs{0};  // last vol / depth change (picos rebuild for a few s)

uint16_t spread(uint8_t nib) {            // 4 bits -> 16 bits, each bit 4 times, MSB first
  uint16_t out = 0;
  for (int i = 3; i >= 0; i--) out = (out << 4) | (((nib >> i) & 1) ? 0xF : 0x0);
  return out;
}

inline void put(uint16_t* buf, int i, uint8_t code) {
  buf[2 * i] = spread(code >> 4);
  buf[2 * i + 1] = spread(code & 0xF);
}

void fill(uint16_t* buf, int n, uint8_t code) {
  for (int i = 0; i < n; i++) put(buf, i, code);
}

void write(const uint16_t* buf, size_t bytes) {
  size_t done;
  i2s_channel_write(tx, buf, bytes, &done, portMAX_DELAY);
}

void sendConst(uint8_t code, uint32_t ms) {
  fill(chunk, CHUNK, code);
  for (uint32_t t = 0; t < ms; t += CHUNK * 1000 / CARRIER) write(chunk, sizeof(chunk));
}

// bach: E^2 is linear in the level index (dac_levels spaces the levels evenly in E^2), and
// the air demodulates d2/dt2 E^2, so a level that follows 1 + m * env * sin() comes out as
// that sine. the carrier stays on at the middle level through rests and tapers, so there's no
// click from switching it on and off.
uint8_t bachLevel() {
  static int idx = 1, k = 0;              // entry, periods into it
  static float phase = 0;                 // cycles, 0..1 (a float time would lose precision)
  const int STEP = (int)lroundf(BACH_NOTE_S * CARRIER);
  if (k == STEP) {
    k = 0;
    if (++idx >= BACH_LEN - 1) idx = 1;   // original plays notes 1 .. LEN-2, then repeats
  }
  uint8_t n = BACH_NOTES[idx];
  float u = (float)k / STEP, env = 1;     // u = fraction of the entry played
  if (u < 0.1f && n != BACH_NOTES[idx - 1]) env = u / 0.1f;
  else if (u > 0.9f && n != BACH_NOTES[idx + 1]) env = (1 - u) / 0.1f;
  k++;
  phase += PITCHES[n] / CARRIER;
  if (phase >= 1) phase -= 1;
  const float M = 0.9f;
  float s = n ? sinf(2 * (float)M_PI * phase) : 0;
  return (uint8_t)lroundf(31.5f * (1 + M * env * s));
}

void musicChunk() {                       // CHUNK periods from the ring (songs) or bach
  static uint8_t lut[64];
  static int lutW = -1;
  if (lutW != want.w) {                   // volume: level L -> level closest to g * E[L]
    lutW = want.w;
    float g = sinf((float)M_PI * lutW / 32.0f);
    for (int L = 0; L < 64; L++) {
      int best = 0;
      for (int j = 1; j < 64; j++)
        if (fabsf(LEVEL_E[j] - g * LEVEL_E[L]) < fabsf(LEVEL_E[best] - g * LEVEL_E[L])) best = j;
      lut[L] = (L && !best) ? 1 : best;
    }
  }
  uint8_t hi = musicSlot(want.theta) << 6;
  bool on = want.on, bach = want.kind == SRC_BACH;
  uint32_t t = tail.load(std::memory_order_relaxed), h = head.load(std::memory_order_acquire);
  if (flushReq) {                         // song changed: skip what's left of the old one
    uint32_t to = flushTo;
    if ((int32_t)(to - t) > 0) t = to;
    flushReq = false;
  }
  for (int i = 0; i < CHUNK; i++) {
    uint8_t code = 0x00;
    if (on && bach) {
      uint8_t L = lut[bachLevel()];
      code = L ? (hi | L) : 0x00;
    } else if (on) {
      if (t != h) {
        uint8_t L = lut[ring[t % RING] & 63];
        t++;
        code = L ? (hi | L) : 0x00;
      } else {
        underruns++;
      }
    }
    put(chunk, i, code);
  }
  tail.store(t, std::memory_order_release);
  write(chunk, sizeof(chunk));
}

void pump(void*) {                        // keeps the i2s dma fed forever
  for (;;) {
    bool wantMusic = want.kind == SRC_BACH || (want.kind == SRC_SONG && songOk);
    if (wantMusic != musicLive) {         // mode switch: marker, then brake while they rebuild
      switching = true;
      // a pico still rebuilding its tone tables (vol / depth change) would miss the marker,
      // so keep the tone loop going until they've had time to finish
      if (!musicLive && millis() - tonesChangedMs < SETTLE_MS) {
        write(bufs[live], sizeof(bufs[0]));
        continue;
      }
      sendConst(musicLive ? MUSIC_EXIT : MUSIC_ENTER, MARKER_MS);
      sendConst(BRAKE_BOTH, SETTLE_MS);
      musicLive = wantMusic;
      switching = false;
      continue;
    }
    switching = false;                    // (in case the wait above was cancelled)
    if (musicLive) musicChunk();
    else write(bufs[live], sizeof(bufs[0]));
  }
}
}

// rebuild the tone loop from `want`; call after changing it. cheap (400 periods), so fine to
// call on every drag event. the new loop starts at the next buffer boundary (<= 10 ms).
// music mode reads `want` directly, so it follows changes within ~5 ms.
void sourceChanged() {
  using namespace src_;
  int th = want.theta < -90 ? -90 : want.theta > 90 ? 90 : want.theta;
  int w = want.w < 1 ? 1 : want.w > 16 ? 16 : want.w;
  int d = want.depth < 0 ? 0 : want.depth > DEPTH_MAX ? DEPTH_MAX : want.depth;
  uint8_t vol = (want.apod ? APOD_CODE_BASE : VOL_CODE_BASE) + w;
  uint8_t dep = DEPTH_CODE_BASE + d;
  static int lastVol = -1, lastDep = -1;
  if (vol != lastVol || dep != lastDep) {
    lastVol = vol;
    lastDep = dep;
    tonesChangedMs = millis();
  }
  int half = toneOk(want.toneHz) ? CARRIER / (2 * want.toneHz) : GATE_LEN / 2;
  uint16_t* b = bufs[1 - live];
  // gate-on half: the angle; gate-off half (or everything, when stopped): brake periods that
  // alternate vol / depth, so the picos' ~6-period sampler always catches both
  for (int p = 0; p < GATE_LEN; p++) {
    bool gateOn = want.on && (p / half) % 2 == 0;
    put(b, p, gateOn ? (uint8_t)(int8_t)th : (p % 2 ? dep : vol));
  }
  live = 1 - live;
}

bool songAvailable() { return src_::songOk; }
const char* sdStatus() { return src_::sdWhy; }   // why music is unavailable, for the UI

// mount the sd card and list its songs. called at boot and again when you tap the greyed-out
// sd row (so a card inserted later works). only from loop()'s task: shares the spi bus with
// the display. logs details over usb serial (pio device monitor).
bool sdMount() {
  using namespace src_;
  if (songOk) return true;
  if (song) song.close();
  openSong = -1;
  SD.end();
  // 4 MHz like seeed's example (SD.begin(21) default): the bus also runs out to the display
  if (!SD.begin(PIN_SD_CS, SPI, 4000000)) {
    sdWhy = "SD mount failed";
    Serial.println("sd: mount failed. card in? FAT32 and <= 32 GB? (exFAT won't mount)");
    return false;
  }
  static const char* const TYPES[] = {"none", "MMC", "SD", "SDHC", "unknown"};
  uint8_t t = SD.cardType();
  Serial.printf("sd: mounted, type %s, %llu MB. files in /:\n", TYPES[t < 4 ? t : 4], SD.cardSize() >> 20);
  nSongs = 0;
  File root = SD.open("/");
  for (File f = root.openNextFile(); f; f = root.openNextFile()) {
    const char* name = f.name();          // just the name, no leading '/'
    size_t n = strlen(name);
    bool isSong = !f.isDirectory() && f.size() > 0 && n > 4 && n - 4 < sizeof(songNames[0])
                  && strcasecmp(name + n - 4, ".bin") == 0 && name[0] != '.';   // skip mac ._ files
    Serial.printf("  %s  %u bytes%s\n", name, (unsigned)f.size(), isSong ? "  <- song" : "");
    if (!isSong || nSongs >= MAX_SONGS) continue;
    snprintf(songPaths[nSongs], sizeof(songPaths[0]), "/%s", name);
    memcpy(songNames[nSongs], name, n - 4);
    songNames[nSongs][n - 4] = 0;
    for (char* c = songNames[nSongs]; *c; c++) if (*c == '_') *c = ' ';
    nSongs++;
  }
  // alphabetical, so the list order doesn't depend on the order files were copied
  for (int a = 1; a < nSongs; a++)
    for (int b = a; b > 0 && strcasecmp(songNames[b - 1], songNames[b]) > 0; b--) {
      char tn[32], tp[48];
      strcpy(tn, songNames[b]); strcpy(songNames[b], songNames[b - 1]); strcpy(songNames[b - 1], tn);
      strcpy(tp, songPaths[b]); strcpy(songPaths[b], songPaths[b - 1]); strcpy(songPaths[b - 1], tp);
    }
  if (nSongs == 0) {
    sdWhy = "No .bin songs";
    Serial.println("sd: no .bin files in the root");
    return false;
  }
  sdWhy = "ok";
  songOk = true;
  return true;
}

int songCount() { return src_::songOk ? src_::nSongs : 0; }
const char* songName(int i) { return src_::songNames[i]; }

bool musicSwitching() { return src_::switching; }
bool musicPlaying() { return src_::musicLive && !src_::switching; }

// seconds into the song (what's being played, roughly), and its length
int songSeconds() {
  using namespace src_;
  uint32_t queued = head - tail;
  return readPos > queued ? (readPos - queued) / CARRIER : 0;
}
int songTotalSeconds() { return src_::songLen / CARRIER; }

// call every loop (same task as the display, since they share the spi bus): tops up the
// ring from the sd card while the music track is selected
void sourcePoll() {
  using namespace src_;
  if (!songOk || want.kind != SRC_SONG) return;
  if (want.song != openSong) {            // (re)open the selected song from the top
    if (song) song.close();
    int k = want.song < nSongs ? want.song : 0;
    song = SD.open(songPaths[k]);
    openSong = want.song;
    songLen = song ? song.size() : 0;
    readPos = gapLeft = 0;
    flushTo = head.load();                // pump drops the old song's queued levels
    flushReq = true;
    Serial.printf("song: %s, %u s\n", songPaths[k], (unsigned)(songLen / CARRIER));
    if (!song) return;
  }
  const uint32_t BLOCK = 4096;
  for (int n = 0; n < 2; n++) {           // at most 8 KB per loop, keeps touch responsive
    uint32_t h = head.load(std::memory_order_relaxed);
    if (RING - (h - tail.load(std::memory_order_acquire)) < BLOCK) return;
    uint32_t i = h % RING, got;
    if (gapLeft) {                        // silence between repeats
      got = gapLeft < BLOCK ? gapLeft : BLOCK;
      if (got > RING - i) got = RING - i;
      memset(ring + i, 0, got);
      gapLeft -= got;
    } else {
      uint32_t want_ = BLOCK < RING - i ? BLOCK : RING - i;
      got = song.read(ring + i, want_);
      readPos += got;
      if (got < want_) {                  // end of song: gap, then from the top
        song.seek(0);
        readPos = 0;
        gapLeft = LOOP_GAP;
      }
    }
    head.store(h + got, std::memory_order_release);
  }
}

void sourceBegin() {
  using namespace src_;
  // sd card on the shared spi bus (display + touch are on it too, lovyangfx shares it)
  Serial.begin(115200);
  SPI.begin(D8, D9, D10, PIN_SD_CS);
  sdMount();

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
  xTaskCreatePinnedToCore(pump, "cmd-pump", 4096, nullptr, configMAX_PRIORITIES - 2, nullptr, 0);
}
