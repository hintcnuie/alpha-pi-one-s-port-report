# Code Architecture — Alpha Pi (One S port, with Zero notes)

Simple technical note. It lists every code file, who imports whom, and how the
host computer and the board exchange data over serial.

> **Scope:** Sections 1–9 describe the **Alpha Pi One S** port (ESP32-S2, four
> buttons A/B/C/D, color screen). They are **not** true for the Alpha Pi Zero.
> Section 10 is the verified architecture of the **Alpha Pi Zero** (ESP32-C3,
> three buttons A/B/C, 5x5 LED matrix). See also the root
> [`../README.md`](../README.md), [`../kids-science/zero-for-beginners.md`](../kids-science/zero-for-beginners.md)
> and the raw exploration record [`../EXPLORATION_2026.md`](../EXPLORATION_2026.md).

## 1. Overview

The work has two sides.

- **Host side** — Python 3 scripts that run on the Mac. They open the serial port,
  push a board program into flash, reset the board, and read back the result.
- **Board side** — MicroPython programs that run on the ESP32-S2. The active program
  is flashed as `main.py` and starts on boot.

The board also ships a **vendor firmware layer** (compiled `.mpy` modules plus a few
readable `.py` files). The board programs call into this layer; they do not replace it.

## 2. Layer Diagram

```text
Mac host (Python 3)
┌──────────────────────────────┐
│ deploy.py                     │
│ deploy_diag.py                │
│ deploy_game.py                │
│ deploy_key_listener.py        │
│ deploy_course.py              │
└───────────────┬──────────────┘
                │ import
                ▼
        ┌───────────────────────┐
        │ host/mp_serial.py     │  open port 115200
        │ raw REPL helper       │  put_file / raw_exec / drain
        └───────────────┬───────┘
                        │ USB serial  /dev/cu.usbmodemAlphaPi_ONES2
═════════════════════════│═════════════════════════════════
ESP32-S2 board (MicroPython)
┌───────────────────────▼───────────────────────┐
│ firmware/boot.py   (hal, os, factory_reset)    │
│        │ runs main.py on boot                  │
├───────────────────────────────────────────────┤
│ board/  main_game.py  (active game)            │
│ board/  key_listener.py / btn_test.py / ...    │
│        │                                        │
│        ├─ from forNewPy1_241113 import *       │
│        │     initPy1() tft isPressed ...       │
│        ├─ st7789  (display driver)             │
│        ├─ machine (Pin, PWM buzzer)             │
│        └─ time / random / gc                    │
└───────────────────────┬───────────────────────┘
                        │ result: traceback / Base64ExceptionHT
                        ▼
                read back by host mp_serial.raw_exec()
```

## 3. Folder Layout

```text
code/
├── ARCHITECTURE.md                 # this file
├── host/                           # shared by both boards
│   ├── mp_serial.py                # serial helper, auto-detects port, base of every deploy script
│   ├── deploy.py                    # One S: push self_test.py
│   ├── deploy_diag.py               # One S: push diag.py
│   ├── deploy_game.py               # One S: push main_game.py (backup old main.py first)
│   ├── deploy_key_listener.py       # One S: push key_listener.py
│   ├── deploy_course.py             # One S: push firmware course reference (A/B check)
│   ├── deploy_c3.py                 # Zero: push given .py as main.py and reset
│   ├── upload_file.py               # Zero: chunked base64 upload (audio .dat etc.)
│   ├── fetch_mpy.py                 # Zero: pull vendor .mpy over serial (writes ./firmware_bin)
│   └── run_probe_c3.py              # Zero: run key_probe_c3.py for a timed session
├── board/
│   ├── main_game.py                 # One S game v2 (One S deliverable)
│   ├── key_listener.py              # One S button snapshot diagnostic
│   ├── btn_test.py                  # One S dual-channel button display
│   ├── diag.py                      # One S minimal probe: draw, key, buzzer
│   ├── self_test.py                 # One S early hardware self-check
│   ├── stress.py                    # One S 8-cycle death/restart stress test
│   ├── hello_only_c3.py             # Zero lesson 1: scroll HELLO only
│   ├── hello_keys_c3.py             # Zero current app: scroll HELLO + A/B/C audio
│   ├── key_probe_c3.py              # Zero timed key probe (60 s)
│   ├── key_listen_c3.py             # Zero old listener (abandoned: long Update() hangs)
│   └── main_safe_c3.py              # Zero safe idle main.py (no Update())
├── firmware/                       # readable vendor .py copies (One S reference, see §6)
│   ├── boot.py                      # firmware boot: testok check, key detect
│   ├── init_ones.py                 # SPI + ST7789 init, MCU wake packet
│   ├── ht_main.py                   # protocol init_files / check_hardware
│   ├── exception_base64_ht.py       # base64 exception transport to host
│   └── course-main-reference.py     # original Walnut lesson program (reference)
└── firmware_bin/                   # Zero binaries (untracked, ~8 MB)
    ├── controlBoard.mpy             # Zero vendor module pulled from board
    ├── basic.mpy / actuator.mpy / sensor.mpy
    ├── alphapi_c3_running_backup.bin
    └── alphapi_c3_safe.bin
```

(There is also an untracked root-level `firmware_bin/` from the first rescue:
`alphapi_c3_full_4MB.bin` and `alphapi_c3_patched.bin`.)

## 4. Host Side

### 4.1 `host/mp_serial.py`

Base serial helper. No other host script talks to the port directly.

| Function | Role |
| --- | --- |
| `open_port()` | Open the auto-detected port (`_detect_port()`: first `/dev/cu.usbmodemAlphaPi*`, else first `/dev/cu.usbmodem*`, fallback `/dev/cu.usbmodemAlphaPi_ONES2`), set 8N1 115200 |
| `drain(fd, t)` | Read available serial text for `t` seconds |
| `repl(fd, cmd, t)` | Send one REPL command |
| `_write_all(fd, data)` | Blocking write, retry on EAGAIN |
| `raw_exec(fd, code, t)` | Run a code block in raw REPL |
| `put_file(fd, name, content)` | Write a file to board flash |
| `get_file(fd, name)` | Read a file back as text |

The raw REPL flow inside `raw_exec`:

```text
Ctrl-C Ctrl-C  stop running program
Ctrl-A         enter raw REPL
send code
Ctrl-D         execute
Ctrl-B         exit raw REPL
```

### 4.2 Deploy scripts and the board file they push

| Host script | Board file pushed as `main.py` | Extra action |
| --- | --- | --- |
| `deploy.py` | `board/self_test.py` | Back up current `main.py` first |
| `deploy_diag.py` | `board/diag.py` | Decode Base64 exception report |
| `deploy_game.py` | `board/main_game.py` | Back up current `main.py` first |
| `deploy_key_listener.py` | `board/key_listener.py` | Delete old `lastkey.txt` |
| `deploy_course.py` | `firmware/course-main-reference.py` | A/B control check |
| `deploy_c3.py <file>` | any Zero program, e.g. `board/hello_only_c3.py` | Takes the path as `argv[1]`; 3x Ctrl-C, raw REPL `repr` write, reset |
| `upload_file.py <local> <name>` | binary file on board (not `main.py`) | 512-byte base64 chunks with per-chunk ACK |
| `fetch_mpy.py` | — (read direction) | Pull `controlBoard/basic/actuator/sensor.mpy` into `./firmware_bin` |

Reference rule: every `deploy_*.py` imports `mp_serial` from the same `host/`
folder. The board file path is resolved relative to the script, so the folder can be
moved without editing hard-coded paths.

Run a deploy from the repository root after activating this project's conda env
(see root `README.md` §3; never install into conda `base`):

```bash
conda activate alphapi
python code/host/deploy_game.py
python code/host/deploy_key_listener.py
python code/host/deploy_c3.py code/board/hello_only_c3.py   # Zero
```

## 5. Board Side

All board programs start the same way:

```python
from forNewPy1_241113 import *
initPy1()
```

This brings up the display and exposes `tft`, `isPressed`, `showStringWithXY`,
`key1` ... `key4`, and the music/sound helpers.

| Board file | Imports | Role |
| --- | --- | --- |
| `main_game.py` | `forNewPy1_241113`, `time`, `machine`, `random`, `gc`, `st7789` | Climb-and-dodge game to 1000 m; swallow chase; best time file; death/win tones |
| `key_listener.py` | `forNewPy1_241113` (or `machine.Pin`), `time` | Poll GPIO + `isPressed`, write snapshot to `lastkey.txt` on any change |
| `btn_test.py` | `forNewPy1_241113`, `st7789`, `time` | Show raw `key1..4` levels and `isPressed(A..D)` side by side |
| `diag.py` | `forNewPy1_241113`, `st7789`, `machine`, `time` | Minimal probe; draw a rect and circle, read A/B, beep, raise result |
| `self_test.py` | `forNewPy1_241113`, `st7789`, `machine`, `time` | Early self-check: color cycle, button poll, buzzer |
| `stress.py` | `forNewPy1_241113`, `st7789`, `machine`, `time`, `gc` | Repeat death tone and end/restart screen 8 times; check for crash |

### 5.1 `main_game.py` internal structure

| Block | Functions / state |
| --- | --- |
| Constants | `GOAL_M`, `PLAYER_SPEED`, `SWALLOW_SPEED`, `BEST_FILE` |
| Audio | `beep(freq, ms)`, `death_tone()`, `win_tone()` |
| Best record | `load_best()`, `save_best(v)` |
| State | `reset()`, `clamp(v, lo, hi)` |
| Simulation | `spawn_obstacle(s)`, `overlap(...)`, `update(s, dt)` |
| Render | `draw_scene(s)`, `draw_end(s, best)` |
| Loop | `main()`: fixed `dt`, update, draw, restart on A, `gc.collect()` |

## 6. Vendor Firmware Layer (One S)

These modules are shipped on the **One S**. They were pulled over serial for inspection.
The compiled `.mpy` binaries are opaque; the readable `.py` files are kept in
`code/firmware/`.

> The Zero has its **own** compiled vendor modules with similar but different names.
> Do not mix them: One S uses `controlBoardOneS.mpy`, Zero uses `controlBoard.mpy`
> (plus `basic.mpy`, `actuator.mpy`, `sensor.mpy`), stored in `code/firmware_bin/`.
> See Section 10.1.

| Module | Type | Role |
| --- | --- | --- |
| `hal.mpy` | compiled | Pin maps: `gpio_map`, `key_map`, `i2c_map`, UART / I2C / Pin objects |
| `machine_helper_one_s.mpy` | compiled | SPI + ST7789 init, `uart_mcu`, `uart_read_com`, `uart_write_com`, checksum |
| `peripheral_one_s.mpy` | compiled | Enumerate secondary MCU peripherals over UART |
| `controlBoardOneS.mpy` | compiled | Key state: `get_key`, `is_button_on`, `keyP`, interrupt, `set_interrupt_status` |
| `forNewPy1_241113.mpy` | compiled | Vendor entry wrapper: `initPy1`, `tft`, `isPressed`, `showStringWithXY`, sound helpers |
| `init_ones.py` | readable | SPI(2) 31.25 MHz, ST7789 128x160; wake secondary MCU with `uart_write(0x0f, [1])` |
| `ht_main.py` | readable | `Start()`: `protocol.init_files()`, `protocol.check_hardware()` |
| `exception_base64_ht.py` | readable | Split a traceback into 60-char Base64 lines for the host |
| `boot.py` | readable | Check `testok`, run `boot_key_detect()`, fall back to `factory_reset` |

### 6.1 Firmware reference flow

```text
forNewPy1_241113.mpy  ── wraps ──▶ machine_helper_one_s.mpy
                                   controlBoardOneS.mpy
                                   peripheral_one_s.mpy
                                   hal.mpy

controlBoardOneS.mpy  ── reads ──▶ keyP bitmask, get_key, is_button_on
peripheral_one_s.mpy  ── talks ───▶ secondary MCU over uart_mcu (TX 3, RX 0)
machine_helper_one_s ── owns ───▶ SPI display bus and MCU UART
hal.mpy               ── gives ──▶ pin numbers to all of the above
```

## 7. Data Flow on a Deploy

1. Host `deploy_*.py` calls `mp_serial.open_port()`.
2. `mp_serial.raw_exec()` sends the code to raw REPL.
3. `mp_serial.put_file()` writes the chosen board program to flash as `main.py`.
4. Host sends `import machine; machine.reset()`.
5. Board runs `boot.py`, then the new `main.py`.
6. On the **One S**, normal `print()` is redirected by the firmware and does not come
   back. The reliable read-back channel is an exception that carries Base64 data
   (on the Zero, plain `print()` over REPL does come back):

```python
import ubinascii
raise Exception(ubinascii.b2a_base64(data).decode())
```

7. Host `raw_exec()` reads the traceback, extracts the Base64 block, and decodes it.

## 8. Probe Evolution Order

The board programs were added in this order, each one narrowing the question:

1. `self_test.py` — confirm display colors, backlight, buzzer, and basic key poll.
2. `diag.py` — smallest safe probe: one rect, one circle, `isPressed("A"/"B")`, beep.
3. `btn_test.py` — compare raw GPIO `key1..4` against `isPressed(A..D)`.
4. `key_listener.py` — record any level change to `lastkey.txt` for later read-back.
5. `stress.py` — check repeated death/restart cycles do not crash the board.
6. `main_game.py` — full board game built on the safe drawing calls confirmed above.

## 9. Constraints and Known Blocker (One S only)

- Safe drawing calls: `tft.fill`, `tft.fill_rect`, `tft.fill_circle`,
  `showStringWithXY`, `clear()`.
- Do **not** call the low-level `tft.text(...)`. It triggers a Guru Meditation crash.
- Screen coordinates must be cast with `int()`. A float coordinate raises
  `can't convert float to int`.
- **Blocked:** the four onboard buttons are scanned by the secondary MCU and reported
  over UART. In a standalone program flashed over serial, that MCU handshake is not
  reproduced, so GPIO reads, `isPressed`, and the `keyP` mask all stay empty. See
  `REPORT.md` Section 5.8 and Section 7 for the evidence and next steps.

---

## 10. Alpha Pi Zero (ESP32-C3) — verified architecture

This section summarizes what was confirmed on the Zero board (see
`../EXPLORATION_2026.md` and `../kids-science/zero-for-beginners.md`). It supersedes
any One S assumption above when working on the Zero.

### 10.1 Verified facts

| Item | Value |
| --- | --- |
| SoC / flash | ESP32-C3 rev0.4, 4 MB flash, 160 MHz, **no PSRAM** |
| MicroPython | 1.19.1 (`3c2d0e8a6-dirty`, 2023-07-18) |
| USB serial port | `/dev/cu.usbmodemAlphaPi2` (115200 8N1) |
| Display | 5x5 LED matrix (25 LEDs), no color screen |
| Keys | A / B / C, **direct GPIO 10 / 1 / 3**, `PULL_DOWN`, pressed = 1 |
| Vendor modules | `controlBoard.mpy`, `basic.mpy`, `actuator.mpy`, `sensor.mpy` (`hal` also present) |
| Co-processor link | UART1, baud ≈460800 (460929 actual), TX=GPIO8, RX=GPIO9 |
| Co-processor duties | 5x5 LED matrix scrolling, audio `.dat` decoding/output |

### 10.2 Board-side program shape (Zero)

```python
import time
import controlBoard as cb
from basic import DataStruct

cb.led_show_string_async(DataStruct("HELLO").StringValue())  # non-blocking, one cycle
cb.play("A.dat")                                             # stream audio via co-processor
```

- **Keys:** `cb.keys["A"].value()` etc. reads GPIO directly. `cb.Update()` copies
  them into `status_list[0:3]`, but **continuous/polling `Update()` hangs the
  co-processor** (even 20 Hz over time). Current app never calls `Update()`; it reads
  keys at 10 Hz and triggers on the 0 -> 1 edge. Long-run hang needs a physical
  USB replug to recover.
- **Display:** `led_show_string_async(DataStruct(text).StringValue())` returns
  immediately; the co-processor scrolls one pass (~3.5 s) and stops. Re-trigger
  every 3.5 s from the main loop for continuous scrolling.
- **Audio:** `cb.play("X.dat")` sends a pre-built file to the co-processor.
  Board format is a private 8-bit unsigned PCM / mono / 22050 Hz WAV
  (`fmt ` chunk 18 bytes, `data` at offset 46, no `LIST`). Host converts TTS WAV to
  this format in `../audio/`; volume is gain applied to the 8-bit samples.
- **REPL:** plain `print()` works over USB (unlike One S). Deployment uses
  `code/host/deploy_c3.py <file>` (writes `repr()` of the file to `main.py`, then
  `machine.reset()`); audio and other binaries use `upload_file.py` in 512-byte
  base64 chunks (never one huge `repr()`).
- **Firmware notes:** The Xiaozhi AI firmware repo (`shj4588/AlphaPi-STEM-XIAOZHI`,
  V2.4.16) is built for this Zero board despite keeping "STEM" in its name. The
  One S 4-in-1 firmware (radio/games) requires 2 MB PSRAM and **cannot** run here.

### 10.3 Flash images (Zero, untracked)

Paths are relative to this file (`code/`).

| Path | Meaning |
| --- | --- |
| `../firmware_bin/alphapi_c3_full_4MB.bin` | first full 4 MB dump (original state) |
| `../firmware_bin/alphapi_c3_patched.bin` | same + 36 bytes changed: `import demo07` disabled |
| `firmware_bin/alphapi_c3_running_backup.bin` | mid-exploration full dump (listener `main.py`) |
| `firmware_bin/alphapi_c3_safe.bin` | same + 10 bytes changed: `cb.Update()` commented (`#NOUPDATE00`) |
| `../alphapi_zero_full_4MB.bin` (repo root) | 2026-12-15 23:05 backup of the current board (`hello_keys_c3` + A/B/C audio) |

Flashing / dumping uses `esptool` from the project conda env (`alphapi`);
see root `README.md` §6. The `read_flash` spellings in older notes are deprecated
aliases of `read-flash` / `write-flash` in esptool 5.x.
