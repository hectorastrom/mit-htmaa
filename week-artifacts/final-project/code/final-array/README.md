# final-array

The tested, working version of the 2-module array plus the touchscreen source board:
angle steering, depth focusing (tones), tones, Bach and sd-card songs. Flash from here.
`../array-tests` and `../source-board` are the scratch copies for new experiments; if they
break, copy these files back over them.

Depth: tap the steering canvas, and on finger lift the modules refocus (they print
`depth -> 0.3 m, rebuilt in N ms`). Focus is only noticeable within ~40 cm of the array
(natural focus D^2 / 4 lambda ~ 0.42 m for the 12 cm aperture). The top corners of the canvas
mean far field. Music uses the depth set before the song started.

```
modules/        micropython for the two pico w modules
  array24_ui.py   follower: decodes SYNC/CMD, drives the 12 h-bridges (same file on both)
  dac_table.py    generated 64-level table (from dac_levels.py), needed on both
  left_boot.py    -> main.py on the LEFT module  (global ch 12..23)
  right_boot.py   -> main.py on the RIGHT module (global ch 0..11)
  dac_levels.py   laptop only: regenerates dac_table.py
  music_to_bin.py laptop only: converts songs to .bin for the sd card
source-board/   platformio project for the xiao esp32-s3 touchscreen (SYNC + CMD leader)
```

## Which module is which

Both modules run the same `array24_ui.py`. The only difference is the `main.py` they boot,
which tells them their position in the array (index of their first channel):

| module | boot file | channels | old name |
|---|---|---|---|
| left  | `left_boot.py`  | 12..23 | main |
| right | `right_boot.py` | 0..11  | secondary |

Label the boards physically. If they are swapped, steering mirrors and the phases across the
seam are wrong.

## Flashing the modules

Plug in **one pico at a time** (or name the port, see below). From `modules/`:

```sh
# LEFT
uvx mpremote cp dac_table.py : + cp array24_ui.py : + cp left_boot.py :main.py + reset

# RIGHT
uvx mpremote cp dac_table.py : + cp array24_ui.py : + cp right_boot.py :main.py + reset
```

With both plugged in, list them with `uvx mpremote devs` and pick one with
`uvx mpremote connect /dev/cu.usbmodemXXXX cp ...`.

To check a board, open its REPL (`uvx mpremote`) and watch the boot output: it prints
`building tables (global ch 12..23)` on the left module and `ch 0..11` on the right, then
`SYNC locked` once the source board is running. To debug by hand, press Ctrl-C and run
`import array24_ui; array24_ui.follow(12)` (12 = left, 0 = right).

`dac_table.py` only needs regenerating if `dac_levels.py` changes: `uv run dac_levels.py`.

## Flashing the source board

From `source-board/` (the first build downloads the toolchain):

```sh
~/.platformio/penv/bin/pio run -t upload
~/.platformio/penv/bin/pio device monitor     # optional: sd card / song logs at 115200
```

## SD card (songs)

FAT32, at most 32 GB, with the songs as `.bin` files in the root. The file name is the name
shown in the UI, with `_` turned into spaces. To make a song, from `modules/`:

```sh
uv run music_to_bin.py path/to/song.mp3 --format u8 --start 0 --len 600 --max-kb 30000 \
    -o World_Hold_On.bin
```

Ready-made songs are in `../array-tests/bins/sd/`.

## Power-up order

Turn on the modules or the source board in either order. The modules wait for SYNC, and if
SYNC drops they let the bridges coast. **Never** run `array24.py` / `array24_hann.py` on a
module while the source board is connected: both would drive the SYNC/CMD lines.
