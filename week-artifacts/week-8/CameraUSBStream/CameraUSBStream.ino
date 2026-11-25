#include <Arduino.h>
#include "esp_camera.h"

// ===========================
// Select camera model in board_config.h
// Tweak stream/sensor options in stream_config.h
// ===========================
#include "board_config.h"
#include "stream_config.h"

// Wire format (little endian), one packet per JPEG frame:
//   4 bytes  magic 0xAA 0x55 0xA5 0x5A
//   4 bytes  JPEG length
//   4 bytes  frame counter
//   N bytes  JPEG data
// The host resyncs on the magic if it ever loses its place.
static const uint8_t FRAME_MAGIC[4] = {0xAA, 0x55, 0xA5, 0x5A};

#if defined(LED_GPIO_NUM)
static void setLed(int intensity) {
  ledcAttach(LED_GPIO_NUM, 5000, 8);
  ledcWrite(LED_GPIO_NUM, intensity);
}
#endif

static void applySensorSettings(sensor_t *s) {
  // initial sensors are flipped vertically and colors are a bit saturated
  if (s->id.PID == OV3660_PID) {
    s->set_vflip(s, 1);
    s->set_brightness(s, 1);
    s->set_saturation(s, -2);
  }

  s->set_framesize(s, STREAM_FRAME_SIZE);
  s->set_quality(s, STREAM_JPEG_QUALITY);

  s->set_hmirror(s, CAM_HMIRROR);
  s->set_vflip(s, CAM_VFLIP ^ (s->id.PID == OV3660_PID));
  s->set_brightness(s, CAM_BRIGHTNESS);
  s->set_contrast(s, CAM_CONTRAST);
  s->set_saturation(s, CAM_SATURATION);
  s->set_special_effect(s, CAM_SPECIAL_EFFECT);
  s->set_wb_mode(s, CAM_WB_MODE);
  s->set_whitebal(s, CAM_AWB);
  s->set_awb_gain(s, CAM_AWB_GAIN);
  s->set_gain_ctrl(s, CAM_AGC);
  if (!CAM_AGC) s->set_agc_gain(s, CAM_AGC_GAIN);
  s->set_gainceiling(s, (gainceiling_t)CAM_GAINCEILING);
  s->set_exposure_ctrl(s, CAM_AEC);
  s->set_aec2(s, CAM_AEC2);
  if (!CAM_AEC) s->set_aec_value(s, CAM_AEC_VALUE);
  s->set_ae_level(s, CAM_AE_LEVEL);
  s->set_bpc(s, CAM_BPC);
  s->set_wpc(s, CAM_WPC);
  s->set_raw_gma(s, CAM_RAW_GMA);
  s->set_lenc(s, CAM_LENC);
  s->set_dcw(s, CAM_DCW);
  s->set_colorbar(s, CAM_COLORBAR);

#if defined(CAMERA_MODEL_M5STACK_WIDE) || defined(CAMERA_MODEL_M5STACK_ESP32CAM)
  s->set_vflip(s, 1);
  s->set_hmirror(s, 1);
#endif

#if defined(CAMERA_MODEL_ESP32S3_EYE)
  s->set_vflip(s, 1);
#endif
}

void setup() {
  // Needs Tools > USB CDC On Boot: Enabled so Serial is the USB port.
  Serial.begin(115200);  // baud is ignored on native USB
  Serial.setTxTimeoutMs(100);
  // Do NOT enable debug output: any text on this port corrupts the stream.

  camera_config_t config;
  config.ledc_channel = LEDC_CHANNEL_0;
  config.ledc_timer = LEDC_TIMER_0;
  config.pin_d0 = Y2_GPIO_NUM;
  config.pin_d1 = Y3_GPIO_NUM;
  config.pin_d2 = Y4_GPIO_NUM;
  config.pin_d3 = Y5_GPIO_NUM;
  config.pin_d4 = Y6_GPIO_NUM;
  config.pin_d5 = Y7_GPIO_NUM;
  config.pin_d6 = Y8_GPIO_NUM;
  config.pin_d7 = Y9_GPIO_NUM;
  config.pin_xclk = XCLK_GPIO_NUM;
  config.pin_pclk = PCLK_GPIO_NUM;
  config.pin_vsync = VSYNC_GPIO_NUM;
  config.pin_href = HREF_GPIO_NUM;
  config.pin_sccb_sda = SIOD_GPIO_NUM;
  config.pin_sccb_scl = SIOC_GPIO_NUM;
  config.pin_pwdn = PWDN_GPIO_NUM;
  config.pin_reset = RESET_GPIO_NUM;
  config.xclk_freq_hz = CAMERA_XCLK_HZ;
  config.frame_size = STREAM_FRAME_SIZE;
  config.pixel_format = PIXFORMAT_JPEG;
  config.grab_mode = STREAM_GRAB_LATEST ? CAMERA_GRAB_LATEST : CAMERA_GRAB_WHEN_EMPTY;
  config.fb_location = CAMERA_FB_IN_PSRAM;
  config.jpeg_quality = STREAM_JPEG_QUALITY;
  config.fb_count = STREAM_FB_COUNT;

  if (!psramFound()) {
    config.fb_location = CAMERA_FB_IN_DRAM;
    config.fb_count = 1;
    config.grab_mode = CAMERA_GRAB_WHEN_EMPTY;
    if (config.frame_size > FRAMESIZE_SVGA) config.frame_size = FRAMESIZE_SVGA;
  }

  esp_err_t err = esp_camera_init(&config);
  if (err != ESP_OK) {
    // Halt loudly; the viewer prints any non-frame text it sees.
    while (true) {
      Serial.printf("Camera init failed with error 0x%x\n", err);
      delay(1000);
    }
  }

  applySensorSettings(esp_camera_sensor_get());

#if defined(LED_GPIO_NUM)
  setLed(LED_FLASH_INTENSITY);
#endif
}

static bool writeAll(const uint8_t *data, size_t len) {
  while (len) {
    size_t n = Serial.write(data, len);
    if (n == 0) return false;  // host not reading / disconnected
    data += n;
    len -= n;
  }
  return true;
}

void loop() {
  static uint32_t frameCount = 0;
#if STREAM_MAX_FPS > 0
  static uint32_t lastSendMs = 0;
  const uint32_t minIntervalMs = 1000 / STREAM_MAX_FPS;
  uint32_t now = millis();
  if (now - lastSendMs < minIntervalMs) {
    delay(1);
    return;
  }
  lastSendMs = now;
#endif

  // Nothing to do until a host has the port open.
  if (!Serial) {
    delay(50);
    return;
  }

  camera_fb_t *fb = esp_camera_fb_get();
  if (!fb) {
    delay(10);
    return;
  }

  uint32_t header[2] = {(uint32_t)fb->len, frameCount++};
  bool ok = writeAll(FRAME_MAGIC, sizeof(FRAME_MAGIC)) && writeAll((const uint8_t *)header, sizeof(header)) && writeAll(fb->buf, fb->len);
  esp_camera_fb_return(fb);

  if (!ok) delay(50);  // back off; the host will resync on the next magic
}
