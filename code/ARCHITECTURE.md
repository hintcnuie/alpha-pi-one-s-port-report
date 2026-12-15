# Code Architecture — Alpha Pi One S Port

Simple technical note. It lists every code file, who imports whom, and how the
host computer and the board exchange data over serial.

> **Scope:** This architecture map is for the **Alpha Pi One S** (ESP32-S2, four
> buttons A/B/C/D, color screen). The **Alpha Pi Zero** (ESP32-C3, three buttons
> A/B/C, 5x5 LED matrix) uses a different firmware layer (`controlBoard`,
> `basic`, `hal`) and is documented in [`../EXPLORATION_2026.md`](../EXPLORATION_2026.md).
> See the root [`README.md`](../README.md) for the full two-board comparison.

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
├── host/
│   ├── mp_serial.py                # serial helper, base of every deploy script
│   ├── deploy.py                    # push self_test.py
│   ├── deploy_diag.py               # push diag.py
│   ├── deploy_game.py               # push main_game.py (backup old main.py first)
│   ├── deploy_key_listener.py       # push key_listener.py
│   └── deploy_course.py             # push firmware course reference (A/B check)
├── board/
│   ├── main_game.py                 # board game v2 (active deliverable)
│   ├── key_listener.py              # button snapshot diagnostic
│   ├── btn_test.py                  # dual-channel button display
│   ├── diag.py                      # minimal probe: draw, key, buzzer
│   ├── self_test.py                 # early hardware self-check
│   └── stress.py                    # 8-cycle death/restart stress test
└── firmware/
    ├── boot.py                      # firmware boot: testok check, key detect
    ├── init_ones.py                 # SPI + ST7789 init, MCU wake packet
    ├── ht_main.py                   # protocol init_files / check_hardware
    ├── exception_base64_ht.py       # base64 exception transport to host
    └── course-main-reference.py     # original Walnut lesson program (reference)
```

## 4. Host Side

### 4.1 `host/mp_serial.py`

Base serial helper. No other host script talks to the port directly.

| Function | Role |
| --- | --- |
| `open_port()` | Open `/dev/cu.usbmodemAlphaPi_ONES2`, set 8N1 115200 |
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

Reference rule: every `deploy_*.py` imports `mp_serial` from the same `host/`
folder. The board file path is resolved relative to the script, so the folder can be
moved without editing hard-coded paths.

Run a deploy from the repository root:

```bash
python3 code/host/deploy_game.py
python3 code/host/deploy_key_listener.py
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

## 6. Vendor Firmware Layer

These modules are shipped on the board. They were pulled over serial for inspection.
The compiled `.mpy` binaries are opaque; the readable `.py` files are kept in
`code/firmware/`.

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
6. Normal `print()` is redirected by the firmware and does not come back. The reliable
   read-back channel is an exception that carries Base64 data:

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

## 9. Constraints and Known Blocker

- Safe drawing calls: `tft.fill`, `tft.fill_rect`, `tft.fill_circle`,
  `showStringWithXY`, `clear()`.
- Do **not** call the low-level `tft.text(...)`. It triggers a Guru Meditation crash.
- Screen coordinates must be cast with `int()`. A float coordinate raises
  `can't convert float to int`.
- **Blocked:** the four onboard buttons are scanned by the secondary MCU and reported
  over UART. In a standalone program flashed over serial, that MCU handshake is not
  reproduced, so GPIO reads, `isPressed`, and the `keyP` mask all stay empty. See
  `REPORT.md` Section 5.8 and Section 7 for the evidence and next steps.
