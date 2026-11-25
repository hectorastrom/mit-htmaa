"""Host-side viewer for CameraUSBStream.

    pip install pyserial opencv-python numpy
    python viewer.py /dev/cu.usbmodemXXXX     # port shown in Arduino IDE
    python viewer.py --list

Press q in the window to quit.
"""
import argparse
import struct
import sys
import time

import cv2
import numpy as np
import serial
import serial.tools.list_ports

from face_tracking import draw_face_box

MAGIC = bytes([0xAA, 0x55, 0xA5, 0x5A])
MAX_FRAME = 1 << 20  # sanity cap, anything larger is a desynced length


def read_frames(ser):
    buf = bytearray()
    while True:
        chunk = ser.read(max(1, ser.in_waiting))
        if chunk:
            buf += chunk
        while True:
            i = buf.find(MAGIC)
            if i < 0:
                del buf[:-3]  # keep a possible partial magic
                break
            if i > 0:
                del buf[:i]  # stray text (e.g. boot logs) before the magic
            if len(buf) < 12:
                break
            length, count = struct.unpack_from("<II", buf, 4)
            if length == 0 or length > MAX_FRAME:
                del buf[:4]
                continue
            if len(buf) < 12 + length:
                break
            jpg = bytes(buf[12 : 12 + length])
            del buf[: 12 + length]
            yield count, jpg


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("port", nargs="?")
    ap.add_argument("--list", action="store_true")
    args = ap.parse_args()

    if args.list or not args.port:
        for p in serial.tools.list_ports.comports():
            print(p.device, "-", p.description)
        return

    ser = serial.Serial(args.port, 115200, timeout=0.1)
    ser.dtr = True  # the ESP32-S3 only streams once the host asserts DTR

    t0, frames, nbytes, fps, kbs, last_count = time.time(), 0, 0, 0.0, 0.0, None
    for count, jpg in read_frames(ser):
        img = cv2.imdecode(np.frombuffer(jpg, np.uint8), cv2.IMREAD_COLOR)
        if img is None:
            continue
        frames += 1
        nbytes += len(jpg)
        dt = time.time() - t0
        if dt >= 1:
            fps, kbs = frames / dt, nbytes / dt / 1024
            t0, frames, nbytes = time.time(), 0, 0
        dropped = 0 if last_count is None else count - last_count - 1
        last_count = count
        draw_face_box(img)
        cv2.putText(img, f"{fps:.1f} fps  {kbs:.0f} KB/s  {len(jpg)/1024:.1f} KB/frame", (6, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 255, 0), 1)
        cv2.imshow("CameraUSBStream", img)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break


if __name__ == "__main__":
    sys.exit(main())
