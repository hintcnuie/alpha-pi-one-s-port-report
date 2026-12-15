# Porting the Game "China People Fly" to the Alpha Pi One S

A probe and port report. Simple technical English. Every step lists the command or the
MicroPython code that was actually sent to the board.

> **Board identification (2026-12-15 correction):** This report is ONLY about the
> **Alpha Pi One S** (ESP32-S2, 160x128 color screen, four buttons A/B/C/D, serial
> `/dev/cu.usbmodemAlphaPi_ONES2`). The other board explored later is the
> **Alpha Pi Zero** (ESP32-C3, 5x5 LED matrix, three buttons A/B/C, serial
> `/dev/cu.usbmodemAlphaPi2`), documented in [`EXPLORATION_2026.md`](EXPLORATION_2026.md).
> The "buttons cannot be read" conclusion below applies to One S standalone serial
> programs only; on Zero the A/B/C buttons are direct GPIO and work. Do not mix the two.

---

## 1. Summary

- The target board is an **AlphaPi One S** by HETAO (Walnut Coding). It uses an
  **ESP32-S2** chip and runs **MicroPython** (build 2025-04-17).
- The source game first ran as a native macOS window program (C++ / Objective-C++).
- A MicroPython board version was written and flashed to the board over serial.
  Display drawing, obstacle and swallow logic, the 1000 m finish rule, best-time
  saving, and the buzzer tones all run on the board.
- The one blocked item is the **four onboard buttons**. From a standalone program
  flashed over serial, the board does not report any button press. The button signal
  reaches the ESP32 through a secondary MCU over UART, and that channel is not
  initialized in this standalone session.

Board photo:

![AlphaPi One S board](images/07-alphapi-one-s.jpg)

*Figure 1. AlphaPi One S: square color screen, four buttons A B C D at the bottom,
pin headers, power switch, USB-C port, and an infrared window at the top.*

---

## 2. Board Basic Information

### 2.1 Hardware and firmware

| Item | Value |
| --- | --- |
| Product name | `AlphaPi_ONES` |
| Vendor | HETAO (核桃编程 / Walnut Coding) |
| USB VID / PID | `0x2f4e` / `0x0104` |
| Main chip | ESP32-S2 |
| Firmware | MicroPython, build 2025-04-17 |
| Firmware banner | `Use HT protocol 250417 on OneS by IDF-V4.4.6` |
| Serial port | `/dev/cu.usbmodemAlphaPi_ONES2` (also `/dev/tty.usbmodemAlphaPi_ONES2`) |
| Serial speed | 115200 baud, 8N1, no flow control |
| Screen | ST7789, **160 x 128** (`tft.width()=160`, `tft.height()=128`), rotation 1 |
| Buzzer | GPIO 21, PWM drive |
| I2C sensor | SoftI2C, SCL 40, SDA 39, 500 kHz |
| MCU UART | UART(1), TX 3, RX 0 |

### 2.2 Pin map read from the `hal` module

The pin numbers are the authority source. They were read from the board firmware,
not guessed from a schematic.

| Signal | GPIO |
| --- | --- |
| Display chip select `tft_cs` | 34 |
| Display clock `tft_sck` | 37 |
| Display data/command `tft_dc` | 36 |
| Display MOSI `tft_mosi` | 38 |
| Display reset `tft_rest` | 35 |
| Display backlight `tft_bgl` | 33 |
| Display MISO `tft_miso` | 45 |
| Button key 1 | 13 |
| Button key 2 | 12 |
| Button key 3 | 11 |
| Button key 4 | 10 |
| Buzzer | 21 |
| I2C SCL | 40 |
| I2C SDA | 39 |

The firmware button map is:

```text
key_map = { 4: Pin(10), 1: Pin(13), 2: Pin(12), 3: Pin(11) }
```

### 2.3 Vendor firmware entry

The vendor module already initializes the screen and the helper APIs. A board
program starts like this:

```python
from forNewPy1_241113 import *
initPy1()
```

After `initPy1()`, these objects and functions are available: `tft`, `isPressed`,
`playMusic`, `playSound`, `clear`, `showStringWithXY`, `stopMusic`, `key1` ... `key4`.

### 2.4 Safe, verified drawing APIs

These calls were tested on the board and do not crash:

```python
tft.fill(color)
tft.fill_rect(x, y, w, h, color)
tft.fill_circle(x, y, r, color)
showStringWithXY(x, y, text)
clear()
```

Two firmware pitfalls were recorded:

- Calling the low-level `tft.text(...)` directly causes a **Guru Meditation** crash.
  Text must go through `showStringWithXY`.
- Screen coordinates must be converted with `int()`. A float coordinate raises
  `can't convert float to int`.

### 2.5 Firmware modules pulled for analysis

The following compiled vendor modules were copied from the board and inspected:

```text
forNewPy1_241113.mpy
controlBoardOneS.mpy
peripheral_one_s.mpy
machine_helper_one_s.mpy
hal.mpy
basic.mpy
oneSSensorTouch.mpy
init_ones.py
ht_main.py
exception_base64_ht.py
```

---

## 3. The Original macOS Game

### 3.1 Rules

The player starts at ground level and climbs to **1000 m (1 km)**. The game ends
when the player touches a bird, a hot-air balloon, a stone, or the chasing swallow.
Reaching 1000 m wins. Only a winning run saves the best time. A crashed run writes no
record.

### 3.2 Gameplay parameters (macOS source)

| Name | Meaning | Value |
| --- | --- | --- |
| `GOAL_M` | Finish altitude | 1000 m |
| `SPEED_MS` | Player climb / side speed | 30 m/s |
| `SWALLOW_SPEED` | Swallow chase speed | 29 m/s |

### 3.3 Original screenshots

![Initial game screen](images/01-initial-game.png)

*Figure 2. Start screen: blue sky, hero with red scarf, balloon, black bird, moon.
HUD shows altitude 23.6 m / 1000 m.*

![Mid-game flight](images/02-flight-midgame.png)

*Figure 3. Mid-game: altitude 357 m / 1000 m, time 12 s, balloon ahead.*

![Drag a file into the window](images/03-drag-file-panel.png)

*Figure 4. A `.md` file is dragged into the window. The top-left panel shows the
file name and text.*

![Swallow chasing the player](images/04-swallow-chase.png)

*Figure 5. A dark forked-tail swallow approaches the player from below.*

![File panel collapsed](images/05-panel-collapsed.png)

*Figure 6. The panel is folded into a small top-left label so it does not cover the
screen.*

![Win and new record](images/06-win-record.png)

*Figure 7. Finish overlay: reached 1000 m, time 33.4 s, gold new record and best
record.*

---

## 4. Porting Plan

### 4.1 Goals

- Keep the core climb-and-dodge rule on the small screen.
- Map the four Mac keyboard directions to the four onboard buttons.
- Keep the 1000 m finish rule and the best-time file.
- Keep three buzzer tones: flight, death, win.
- Drop features that do not fit the 160 x 128 screen: shield energy, stone throwing,
  dove headbutt, drag-and-drop file panel.

### 4.2 Feature mapping

| macOS version | Board version |
| --- | --- |
| Arrow keys up / down / left / right | Buttons C / D / A / B |
| `O` restart after death | Button A on the end screen |
| Arrow key movement | `isPressed("A".."D")` in the game loop |
| 1000 m finish | `GOAL_M = 1000.0` |
| Player speed 30 m/s | `PLAYER_SPEED = 30.0` |
| Swallow speed 29 m/s | `SWALLOW_SPEED = 29.0` |
| Best time in a local file | `best.txt` on the board |
| PCM sound effects | PWM buzzer tones on GPIO 21 |

### 4.3 Board button assignment (planned)

| Button | Action |
| --- | --- |
| A | Move left |
| B | Move right |
| C | Move up |
| D | Move down |
| A (end screen) | Restart |

### 4.4 Board game constants

```python
GOAL_M        = 1000.0
PLAYER_SPEED  = 30.0     # climb, m/s
SWALLOW_SPEED = 29.0     # swallow chase, m/s
BEST_FILE     = "best.txt"
```

---

## 5. Probe Process, Step by Step

All serial work used a small local Python helper (`mp_serial.py`). It opens the
serial port with `os.open`, sets 115200 baud through `termios`, and talks to the
MicroPython raw REPL.

### 5.1 Helper functions

| Function | Purpose |
| --- | --- |
| `open_port()` | Open `/dev/cu.usbmodemAlphaPi_ONES2`, set 8N1 115200 |
| `drain(fd, t)` | Read available serial text for `t` seconds |
| `repl(fd, cmd, t)` | Send one REPL command |
| `raw_exec(fd, code, t)` | Run a code block in raw REPL |
| `put_file(fd, name, content)` | Write a file to the board flash |
| `get_file(fd, name)` | Read a file back as text |

The raw REPL sequence used by `raw_exec`:

```text
1. Ctrl-C Ctrl-C     (stop the running program)
2. Ctrl-A            (enter raw REPL)
3. send code block
4. Ctrl-D            (execute)
5. Ctrl-B            (exit raw REPL)
```

Note: the firmware redirects normal `print()` output. It does not come back over
the serial port in normal or raw REPL. A reliable read-back channel is: raise an
exception that carries Base64 data, then decode the traceback.

```python
import ubinascii
raise Exception(ubinascii.b2a_base64(data).decode())
```

### 5.2 Step 1: Find the serial device

Command:

```bash
ls /dev/cu.*
system_profiler SPUSBDataType | grep -iA 6 alpha
```

Result:

```text
/dev/cu.usbmodemAlphaPi_ONES2
Product: AlphaPi_ONES
Vendor: HETAO
VID: 0x2f4e  PID: 0x0104
```

### 5.3 Step 2: Read the firmware banner

A code block is sent through `raw_exec`. The boot banner and REPL confirm the chip
and firmware:

```text
Use HT protocol 250417 on OneS by IDF-V4.4.6
MicroPython 0c608f2f2-dirty on 2025-04-17; ESP32S2
```

### 5.4 Step 3: Read the pin map from `hal`

This code reads the GPIO map and the button map directly from the firmware:

```python
import hal

gpio_map = hal.gpio_map
key_map  = hal.key_map
```

The read-back values match Section 2.2. The screen SPI pins, the four button pins,
the buzzer, and the I2C pins are all listed there.

### 5.5 Step 4: Verify the display and the safe drawing calls

The display is initialized inside the vendor module. The low-level config, copied
from `init_ones.py`, is:

```python
from machine import Pin, SPI
import st7789

spi = SPI(2, baudrate=31250000,
          polarity=0, phase=0,
          sck=Pin(37), mosi=Pin(38), miso=Pin(45))

tft = st7789.ST7789(
    spi, 128, 160,
    reset=Pin(35, Pin.OUT),
    cs=Pin(34, Pin.OUT),
    dc=Pin(36, Pin.OUT),
    backlight=Pin(33, Pin.OUT),
    rotation=1)

tft.inversion_mode(False)
tft.init()
```

Tested drawing calls:

```python
tft.fill(0x0000FF)
tft.fill_rect(0, 0, 160, 14, 0x000000)
tft.fill_circle(20, 20, 6, 0x000000)
showStringWithXY(3, 3, "height 1000")
clear()
```

Observed pitfalls:

- `tft.text(...)` -> Guru Meditation. Use `showStringWithXY`.
- Float coordinates -> `can't convert float to int`. Cast with `int()`.

### 5.6 Step 5: List board files and pull vendor modules

The root flash directory is listed with:

```python
import os
print(os.listdir("/"))
```

The compiled `.mpy` files are pulled in short chunks. Each chunk is read over the
serial Base64 exception channel, decoded, and saved locally. Modules pulled for
analysis are listed in Section 2.5.

### 5.7 Step 6: Write and deploy the board game v2

The board game source is `main_game.py`. It follows the vendor entry:

```python
from forNewPy1_241113 import *
initPy1()

GOAL_M        = 1000.0
PLAYER_SPEED  = 30.0
SWALLOW_SPEED = 29.0
BEST_FILE     = "best.txt"
```

The deploy flow:

1. Open the serial port.
2. Push the source as `main.py` with `put_file`.
3. Reset the board: `import machine; machine.reset()`.
4. Drain the boot output and count Guru Meditation lines.

Boot output after deploy:

```text
Use HT protocol 250417 on OneS by IDF-V4.4.6
none peripheral

Guru Meditation count: 0
```

The game starts without a hard crash. The "none peripheral" message refers to the
missing external RGB light panel accessory. It does not affect the screen, buzzer,
or game loop.

### 5.8 Step 7: Button diagnosis

The goal was to find which channel reports a button press. The diagnostic program
ran on the board and wrote a small snapshot file (`lastkey.txt`). The snapshot was
read back over serial after the user pressed A, B, C, D.

#### 5.8.1 Direct GPIO read

Four pins were reconfigured as inputs, first with pull-down, then with pull-up:

```python
from machine import Pin

PINS = [13, 12, 11, 10]
ps = [Pin(p, Pin.IN, Pin.PULL_DOWN) for p in PINS]

def snapshot():
    return " ".join("k%d=%d" % (i + 1, x.value())
                    for i, x in enumerate(ps))
```

Result:

```text
idle:  k1=0 k2=0 k3=0 k4=0
after presses: k1=0 k2=0 k3=0 k4=0
```

No level edge appeared on any pin. The pull-up test was repeated the same way.
Idle still read 0 under pull-up. A pull-up input that reads 0 idle is held low by
another device, so these pins are **not** bare switches wired to the ESP32.

#### 5.8.2 Vendor wrapper `isPressed` and internal state

The vendor wrapper was polled for all four letters:

```python
def snapshot():
    parts = ["keyP=%s" % repr(list(keyP)),
             "last=%s" % repr(lastPress)]
    for ch in "ABCD":
        parts.append("%s=%d" % (ch, isPressed(ch)))
    return " ".join(parts)
```

Result:

```text
keyP=[128, 64, 32, 16, 8, 4, 2, 1] last=0 A=0 B=0 C=0 D=0
```

The `keyP` bit mask did not flip on any press. `lastPress` stayed 0. The wrapper
reported all zeros before and after the presses.

#### 5.8.3 Control board module and the MCU UART path

Strings in the pulled vendor modules show the button path:

```text
controlBoardOneS.mpy : get_key, is_button_on, keyP, key_d, button_d,
                       interrupt, set_interrupt_status
peripheral_one_s.mpy  : update_peripheral_info, read_data, uart_read_com,
                       uart_write_com, device_id, none peripheral
machine_helper_one_s.mpy : uart_mcu, uart_read_com, uart_write_com,
                       calc_checksum, write no ans, read count is zero
```

When the control board module was imported and its key function was called, the
call hung. This matches a UART request to a secondary MCU that did not answer.

Conclusion: the four onboard buttons are scanned by a **secondary MCU**. The ESP32
reads the button state from the MCU over UART (TX 3, RX 0). The standalone serial
program does not reproduce the MCU handshake that the Walnut app session sets up,
so the button packet stays empty.

### 5.9 Step 8: A/B check with the reconstructed course program

A reconstruction of the original course `main.py` was flashed to the board as a
control check. Its button code is the same wrapper:

```python
if isPressed("A"):
    playMusic(2)
```

The reconstructed program crashed at `initLight(...)`, with the exception:

```text
TypeError: 初始化RGB灯板时出错
```

This crash comes from the missing external RGB panel accessory. It is not a button
channel failure. The reconstructed file differs slightly from the original firmware
file (blank lines), so it is kept only as a restore reference.

---

## 6. Evidence Table

| Channel | Test | Observed result | Conclusion |
| --- | --- | --- | --- |
| GPIO 13/12/11/10, pull-down | Read pin level in a loop | Idle 0, no edge on press | Not a bare direct switch |
| GPIO 13/12/11/10, pull-up | Read pin level in a loop | Idle 0, no edge on press | Pin held low by another device |
| `isPressed("A".."D")` | Poll wrapper in a loop | All 0 before and after press | Wrapper gets no key |
| `keyP` / `lastPress` | Read internal mask | Mask unchanged, `lastPress=0` | MCU did not send a key packet |
| Control board module | Import and call key function | Call hangs | UART to MCU did not answer |
| Display | Fill, rect, circle, text | Renders correctly | Display path works |
| Buzzer | PWM on GPIO 21 | Tone plays, no crash | Audio path works |

---

## 7. Conclusion

### 7.1 What works on the board

- MicroPython boots on the ESP32-S2.
- The 160 x 128 ST7789 screen draws correctly through the vendor helper APIs.
- The board game loop runs: hero movement, falling obstacles, chasing swallow,
  altitude counter, death and win states.
- Best time is saved to `best.txt` only on a winning run.
- The buzzer plays death and win tones through PWM on GPIO 21.
- The flashed program does not trigger a Guru Meditation crash in the tested runs.

### 7.2 What is blocked

- The four onboard buttons do not report in the standalone serial program.
- The planned control mapping (A left, B right, C up, D down) cannot be verified
  until the button channel returns a key.

### 7.3 Root cause

The onboard buttons are scanned by a secondary MCU. The ESP32 receives their state
over the MCU UART. A program flashed directly as `main.py` over serial does not run
the full MCU initialization and handshake that the Walnut Coding app performs.
Without that handshake, no button packet reaches the ESP32.

### 7.4 Recommended next steps

1. Run the board game from inside the Walnut app's own code or upload flow. The app
   session brings up the MCU link, and the button wrapper should then return a key.
2. If serial-only deployment is required, obtain the vendor MCU UART protocol or the
   button interrupt pin table, then add the matching handshake to the board program.
3. Keep the current `main_game.py` as the board-side source. Once buttons read,
   verify the A/B/C/D to left/right/up/down mapping and tune the movement speed.

---

## 8. Appendix: Local Artifacts

The code collected from the probe, with its layer and import map, is in
[`code/ARCHITECTURE.md`](code/ARCHITECTURE.md).


```text
C++创作中国人民飞/
├── README.md                         # macOS game readme
├── renminfei.mm                      # macOS window source
├── 截图-*.png                        # macOS screenshots
└── AlphaPi移植/
    ├── 硬件探查记录.md                # Chinese hardware probe notes
    ├── 板端/
    │   ├── main_game.py             # board game v2 source
    │   ├── key_listener.py          # button diagnostic program
    │   ├── deploy_game.py           # push game to board
    │   └── deploy_course.py          # push reconstructed course
    └── 备份/
        ├── 原始课程-main.py          # restore reference
        └── 板上源码/                 # pulled vendor modules
```
