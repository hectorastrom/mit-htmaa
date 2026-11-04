#ifndef STREAM_CONFIG_H
#define STREAM_CONFIG_H

// Compile-time options for CameraUSBStream. Edit, then reflash.
// These replace the sliders/toggles from the CameraWebServer web UI.

// ===========================
// Stream / transport
// ===========================
// Frame size of the JPEG stream. Full-speed USB (12 Mbit/s) carries roughly
// 0.5-1 MB/s in practice, so QVGA..VGA is the sweet spot. Options:
//   FRAMESIZE_QQVGA (160x120)  FRAMESIZE_QVGA (320x240)  FRAMESIZE_CIF (400x296)
//   FRAMESIZE_HVGA (480x320)   FRAMESIZE_VGA (640x480)   FRAMESIZE_SVGA (800x600)
//   FRAMESIZE_XGA (1024x768)   FRAMESIZE_HD (1280x720)   FRAMESIZE_UXGA (1600x1200)
#define STREAM_FRAME_SIZE FRAMESIZE_VGA

// JPEG quality: 0-63, LOWER = better quality / bigger frames.
#define STREAM_JPEG_QUALITY 12

// Max frames per second sent over USB (0 = as fast as the link allows).
#define STREAM_MAX_FPS 0

// Frame buffers in PSRAM. 2 lets the sensor capture while a frame is sending.
#define STREAM_FB_COUNT 2

// Camera clock. 20 MHz is the stock value.
#define CAMERA_XCLK_HZ 20000000

// Drop the newest frame instead of stalling when the host isn't reading
// (true = always send the latest frame, never queue stale ones).
#define STREAM_GRAB_LATEST true

// ===========================
// Sensor settings (web UI equivalents)
// ===========================
#define CAM_HMIRROR 0         // 0/1
#define CAM_VFLIP 0           // 0/1
#define CAM_BRIGHTNESS 0      // -2..2
#define CAM_CONTRAST 0        // -2..2
#define CAM_SATURATION 0      // -2..2
#define CAM_SPECIAL_EFFECT 0  // 0 none, 1 negative, 2 grayscale, 3 red, 4 green, 5 blue, 6 sepia
#define CAM_WB_MODE 0         // 0 auto, 1 sunny, 2 cloudy, 3 office, 4 home
#define CAM_AWB 1             // auto white balance
#define CAM_AWB_GAIN 1
#define CAM_AGC 1             // auto gain
#define CAM_AGC_GAIN 0        // 0..30, only used if CAM_AGC is 0
#define CAM_GAINCEILING 0     // 0..6 (2x .. 128x)
#define CAM_AEC 1             // auto exposure
#define CAM_AEC2 0            // night-mode style exposure DSP
#define CAM_AEC_VALUE 300     // 0..1200, only used if CAM_AEC is 0
#define CAM_AE_LEVEL 0        // -2..2
#define CAM_BPC 0             // black pixel correction
#define CAM_WPC 1             // white pixel correction
#define CAM_RAW_GMA 1
#define CAM_LENC 1            // lens correction
#define CAM_DCW 1             // downsize EN
#define CAM_COLORBAR 0        // test pattern

// ===========================
// LED flash (only if the board defines LED_GPIO_NUM)
// ===========================
#define LED_FLASH_INTENSITY 0  // 0 = off, up to 255

#endif  // STREAM_CONFIG_H
