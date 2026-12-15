# Alpha Pi One S V1.8 探索记录（2026-12-16）

本文记录对当前 USB 上的 **Alpha Pi One S V1.8**（四键彩屏板）的实测探索，
方法与 Zero（见 [`EXPLORATION_2026.md`](EXPLORATION_2026.md)）一致：
先认板 → 备份 → 读固件/引脚 → 写示例 → 尝试上传。
面向小学生的成品科普文见 [`kids-science/one-s-for-beginners.md`](kids-science/one-s-for-beginners.md)。

## 0. 结论速览

| 项 | 实测值 |
| --- | --- |
| USB 串口 | `/dev/cu.usbmodemAlphaPi_ONES2`（产品名 `AlphaPi_ONES`） |
| USB VID/PID | `0x2f4e / 0x0104` |
| 芯片 | **ESP32-S2R2 rev1.0**，单核 240MHz |
| Flash / PSRAM | **8MB Flash（Quad） + 内嵌 2MB PSRAM** |
| 固件 | MicroPython，构建 2025-04-17，横幅 `Use HT protocol 250417 on OneS by IDF-V4.4.6` |
| 屏幕 | ST7789 / ST7735，物理 128×160，横屏 160×128，SPI(2) 31.25MHz |
| 按键 | A/B/C/D 由协处理器扫描，经 UART1(TX3/RX0) 上报，高电平有效 |
| 厂方入口 | `from forNewPy1_241113 import *` → `initPy1()` |
| 打印回读 | `print()` 被固件重定向，**不回传**；回读须用 base64 异常通道 |

`esptool flash-id` 原文关键行：`Detected flash size: 8MB`、`Embedded PSRAM 2MB`。

## 1. 备份

全片 8MB 已备份到 `alphapi_one_s_v18_full_8MB.bin`（未纳入仓库，体积大）：
MD5 `03c4217dab2c18eb3ad6f8c10a9d7c4a`，耗时约 9 分钟（`--no-stub`，125 kbit/s）。

```bash
python -m esptool --port /dev/cu.usbmodemAlphaPi_ONES2 --chip esp32s2 --no-stub \
  read-flash 0x0 0x800000 alphapi_one_s_v18_full_8MB.bin
```

## 2. 文件系统（从板上回读）

根目录含完整厂方运行库，关键项：
`forNewPy1_241113.mpy`（入口）、`controlBoardOneS.mpy`、`hal.mpy`、
`machine_helper_one_s.mpy`、`peripheral_one_s.mpy`、`init_ones.py`、`ht_main.py`、
`main.py`、`boot.py`、`testok`，以及大量 `*.mpy` 执行器/传感器模块
（`oneSActuator*`、`oneSSensor*`、`mode_*`（AI 视觉）、`forAiPy3.mpy` 等）
和 `*.htbmp` / `*.dat` 图音素材。说明这块 V1.8 固件比早期 REPORT 记录的更丰富。

`hal` 引脚映射（回读原文）：
- `gpio_map`：`tft_cs=34, tft_sck=37, tft_dc=36, tft_miso=45, tft_rest=35, tft_bgl=33, tft_mosi=38, buzzer=21`
- `key_map`：`{4: Pin(10), 1: Pin(13), 2: Pin(12), 3: Pin(11)}`

## 3. 通信方式

`code/host/mp_serial.py` 的 raw REPL 可用，但 One S 的 `print()` 被重定向，
可靠回读须把数据 base64 编码后塞进异常抛出，主机端从 traceback 提取。
`code/host/probe_ones_v18.py` 用该方法成功回读了 `os.listdir('/')`、`main.py` 内容、`hal` 映射。

## 4. 按键：为什么"看起来读不到"

早期 [`REPORT.md`](REPORT.md) 的结论是 standalone 串口程序读不到按键。原因链：

1. One S 的按键**物理上连到协处理器**，不是直连 ESP32-S2（与 Zero 相反）。
2. 厂方 `isPressed()` 依赖 `initPy1()` 建立的 UART 握手，向协处理器"问"按键状态。
3. 在独立 REPL 里**重复调用 `initPy1()`** 会冲撞已经初始化过的协处理器，
   导致它不再应答 → 整机 REPL 假死。本次探测正是在备份后的硬重启 + REPL 里再 `initPy1()` 时触发。

结论：写示例时把 `initPy1()` 放在 `main.py` 开头、开机只调用一次即可，
不要在 REPL 里反复调用。这与 Zero 的"按键直读 GPIO、别碰 Update()"是两套不同的坑。

## 5. 事故与恢复（重要教训）

**现象**：备份完成（esptool 结束会 hard reset）后，板子重启运行厂方 `main.py`
→ `initPy1()` 等协处理器握手 → REPL 完全无回显。

**已尝试无效的软件手段**：多次 Ctrl-C、Ctrl-D 软复位、esptool chip-id / `--no-stub`
连接触发硬复位、DTR/RTS 翻转、抢占启动窗口。全部无回显 —— 因为 esptool 的复位
只重启 ESP32-S2，不重启协处理器。

**可行恢复**：物理拔插 USB（断电让协处理器一起复位）。恢复后用
`code/host/deploy_ones.py` 覆盖 `main.py` 即可；应急可用
`code/board/main_safe_ones.py`（只 sleep、不碰协处理器）先让 REPL 稳定。

> 与 Zero 的假死同源：都是协处理器被高频/重复访问拖死，软件复位无效，需物理断电。
> Zero 当时还用"改 flash 镜像禁用 demo07/Update()"救回；One S 的镜像里 `initPy1()`
> 副本很多（磨损均衡），直接改镜像不如拔插 + REPL 覆盖稳妥。

## 6. 本次新增文件

- 板端：`code/board/hello_display_ones.py`（彩屏 HELLO）、
  `code/board/hello_keys_ones.py`（四键 + 声音）、`code/board/main_safe_ones.py`（救援待机）
- 主机：`code/host/probe_ones_v18.py`（身份探测）、`code/host/probe_ones_keys.py`（按键通道探测）、
  `code/host/deploy_ones.py`（带备份的 One S 部署器）
- 科普：`kids-science/one-s-for-beginners.md` +
  `one-s-board-map.svg`、`deploy-ones-flow.svg`、`flash-firmware.svg`
