# Alpha Pi 板子探索仓库

本仓库记录了三块 **不同** 的 HETAO / 核桃编程 Alpha Pi 教育板的探索、开发和刷机资料，
外加一块作为**基础参照**的通用板 **ESP32-C3 Super Mini**（见第 0 节）。
**先确认你手上的是哪一块，再看对应文档。** 最新加入的是带轮子的 **Alpha Pi Mini 循迹小车**。

| Alpha Pi Zero | Alpha Pi One S | Alpha Pi Mini（最新） |
| --- | --- | --- |
| ![Alpha Pi Zero](images/08-alphapi-zero.png) | ![Alpha Pi One S](images/07-alphapi-one-s.jpg) | ![Alpha Pi Mini](images/09-alphapi-mini-top.jpg) |
| 5×5 点阵 + A/B/C 三键 + USB-C（右侧） | 160×128 彩屏 + A/B/C/D 四键 | 两轮小车 + A/B 两键 + 循迹探头 |

---

## 0. 先有基础板，才有 Alpha Pi

在认识三块 Alpha Pi 之前，先看一块**"素板"**：**ESP32-C3 Super Mini**（板面 `V1601`）。
它不是核桃编程的产品，而是到处都能买到的通用开源开发板；本仓库把它当作**参照物**——
Alpha Pi 用的就是同一颗乐鑫 ESP32-C3 家族芯片。

![ESP32-C3 Super Mini 正面](images/19-esp32-c3-supermini-front.jpg)

> 正面：USB-C、BOOT / RST 两颗按键、`ESP32-C3FH4` 芯片、40MHz 晶振、红色陶瓷天线；
> 背面丝印把 13 个 GPIO 编号全标了出来。三张实物照 `images/19~21-*.jpg`，
> 引脚图 [`kids-science/esp32-c3-supermini-board.svg`](kids-science/esp32-c3-supermini-board.svg)。

### 0.1 基础板的底子

| 项目 | ESP32-C3 Super Mini |
| --- | --- |
| 大脑 | ESP32-C3FH4，RISC-V 单核 160 MHz，封装内 4MB flash，400 KB SRAM |
| 无线 | 2.4 GHz Wi-Fi 4 + 蓝牙 5 (LE)，陶瓷天线 |
| USB | **原生 USB Serial/JTAG**（GPIO18/19），无 CH340/CP2102 转串口芯片 |
| 引脚 | 13 个 GPIO 全引出（0～10、20、21）且**丝印标编号**；5V / G / 3.3 电源脚 |
| 板载设备 | 仅 1 颗 GPIO8 蓝灯、BOOT/RST 两键、3.3V LDO、晶振 |
| 供电 | USB-C 5V → 板载 LDO → 3.3V；也可从 `5V` 脚供电 |
| 软件 | 标准 MicroPython / Arduino，`machine.Pin`、`network` 等通用 API |
| 刷机 | BOOT + RST 实体键，按住 BOOT 点 RST 即可进下载模式，随时能救 |

**关键点：它是一间"空房子"**——没有协处理器、没有屏幕、没有喇叭、没有电池管理，
所有引脚和电路都露在外面，最适合弄明白"电从哪来、脚怎么用、程序怎么进"。

### 0.2 在这块基础板之上：Alpha Pi 多出来的板载设备与能力

核桃编程做的事，是在同一颗（或同家族）芯片外面**补齐一整套后勤部队**，
把它变成一块开箱即用的教育板：

| 能力 | 基础板 Super Mini | **Alpha Pi Zero** | **Alpha Pi One S** |
| --- | --- | --- | --- |
| 主控 | ESP32-C3 rev0.4 / 4MB | **同为 ESP32-C3** rev0.4 / 4MB | ESP32-S2 |
| 显示 | 1 颗 GPIO8 蓝灯 | **5×5 点阵（25 颗 LED）**，能滚字 | **ST7789 160×128 彩屏**（SPI2 31.25 MHz），能画图 |
| 声音 | 无 | **喇叭 + 音频解码**，私有 `.dat` 格式（22050 Hz / 8bit / 46 字节头） | **蜂鸣器**（GPIO21 PWM），能唱歌 |
| 按键 | BOOT / RST | **A/B/C 三键**（直读 GPIO 10 / 1 / 3） | **A/B/C/D 四键** |
| 传感器与扩展 | 13 个 GPIO 裸露 | **SC7A20 加速度计**；**P1/P2 扩展口**（P1→GPIO5、P2→GPIO4），可插红外/RGB 配件 | **2MB PSRAM**（"大书包"），撑得起 AI 与网络电台 |
| 协处理器 | **无** | **有一颗国产 MCU**：UART1 TX=8 / RX=9 @460800，专管点阵、录音播放、加速度计 | **有**，同家族设计 |
| 软件 | 标准 MicroPython | 厂方私有 `controlBoard` / `basic` / `actuator` / `sensor` `.mpy` | `forNewPy1_241113` / `initPy1()` |
| 供电 | 5V → 3.3V LDO | USB-C + 板内电源管理 | USB-C + 板内电源管理 |

由此带来的**能力**（这才是教育板的重点）：

- **Zero**：点阵滚 HELLO、播放录音/自制的中文欢迎语、按键发声，
  接上 P1 红外模块 + P2 RGB 彩灯板就能做"有人来就写字、说话、闪灯"的迎宾小机器人，
  还能刷小智 AI 固件。全部靠 `cb.led_show_string_async()`、`cb.playAsync()`、
  `actuator.ShowRainbow()`、`sensor.read_infrared_sensor()` 这些现成积木。
- **One S**：彩屏画 HELLO、四键换色唱歌、刷"四合一"固件玩小智 AI 与网络收音机，
  靠的是屏幕驱动 + 蜂鸣器 + PSRAM + 协处理器这一整套板载设备。
- **Mini 小车**（同为 ESP32-C3）更极端：两路减速电机、循迹探头、14500 锂电与充电管理，
  塞进一块带 LEGO 孔位的小车板里。

> 换句话说：**基础板把 13 只手全交给你，Alpha Pi 把一整个电子实验室压缩、叠放、
> 排布进同样小的板子里**，还写好了现成积木，让小朋友上课时只想"我要做什么"，
> 不用先焊一星期电路。个头没大多少，能做的事却多得多。

### 0.3 发展顺序与 Alpha Pi 的来源

```
2014 ESP8266（5 美元 Wi-Fi 模块，被创客"反客为主"）
  → 2016 ESP32（双核 + 蓝牙 + ESP-IDF）
  → 2019 ESP32-S2（One S 的大脑）
  → 2020.11 ESP32-C3（乐鑫首款 RISC-V，内置 USB Serial/JTAG 与封装内 Flash）
  → 通用开发板如 ESP32-C3 Super Mini（把芯片、天线、稳压、USB 做成最小系统）
  → 核桃编程在同类芯片上加屏幕/声音/按键/协处理器/电源管理/外壳
  → Alpha Pi Zero、One S、Mini 教育板
```

面向小学生的完整故事、引脚定义、常用命令、刷固件与联网、供电引申，
单独写在 [`kids-science/esp32-c3-supermini-for-beginners.md`](kids-science/esp32-c3-supermini-for-beginners.md)。

---

## 1. 三块板子，千万别混

| 项目 | Alpha Pi Zero（本次探索对象） | Alpha Pi One S |
| --- | --- | --- |
| 按键 | **3 个：A / B / C** | **4 个：A / B / C / D** |
| 主控 | ESP32-C3（rev0.4，4MB flash，160 MHz） | ESP32-S2 |
| 显示 | 无彩屏，**5×5 点阵 LED** + 语音 | ST7789 **160×128 彩屏** + 蜂鸣器 |
| 串口 | `/dev/cu.usbmodemAlphaPi2` | `/dev/cu.usbmodemAlphaPi_ONES2` |
| 固件入口 | `controlBoard` / `basic` / `hal` / `ht_main` | `forNewPy1_241113` / `initPy1()` |
| MicroPython | 1.19.1（2023-07-18 构建） | 2025-04-17 构建 |
| 按键通路 | **按键直连 GPIO**：A=10、B=1、C=3，按下=1 | **同样直读 GPIO**：`key1..4.value()`（A/B/C/D），`isPressed()` 亦一致，高电平有效 |
| 主要文档 | [`EXPLORATION_2026.md`](EXPLORATION_2026.md) | [`REPORT.md`](REPORT.md) |
| 入门科普文 | [`kids-science/zero-for-beginners.md`](kids-science/zero-for-beginners.md) | [`kids-science/one-s-for-beginners.md`](kids-science/one-s-for-beginners.md) |
| 板子展示 | — | [`kids-science/one-s-showcase.md`](kids-science/one-s-showcase.md) |

### 1.0 Alpha Pi Mini（第三块板，探索中）

| 项目 | Alpha Pi Mini |
| --- | --- |
| 形态 | 两轮差速循迹小车，黄色减速箱 + 轮胎 |
| 主控 | ESP32-C3 QFN32 rev0.4，4MB Flash，160MHz |
| 串口 | `/dev/cu.usbmodemAlphaPi_MINI2` |
| 已确认 | USB 厂商 HETAO / 产品 AlphaPi_MINI；板面丝印 `HT-CT_AlphaPi_Mini_V1.0.010.240704`；A/B 按键、循迹探头、USB、电池盒、LEGO 孔位 |
| 未确认 | GPIO 映射、电机驱动、循迹电平、厂方 API、完整 Flash 备份、REPL 恢复方式 |
| 探索记录 | [`EXPLORATION_ALPHA_PI_MINI.md`](EXPLORATION_ALPHA_PI_MINI.md) |
| 入门科普文 | [`kids-science/mini-for-beginners.md`](kids-science/mini-for-beginners.md) |
| 安全探针 | [`code/host/probe_mini_safe.py`](code/host/probe_mini_safe.py) |
| 巡线模板 | [`code/board/mini_line_follower_template.py`](code/board/mini_line_follower_template.py) |

> Mini 当前状态：USB 能识别、芯片身份能读到一次，但后续串口/下载模式无响应。
> 需要物理断电拔插或按住板上按键再上电后才能继续。不要在没有完整备份前写 `main.py` 或刷机。

### 1.1 之前文档里的问题，在这里更正

- `REPORT.md` 和 `code/ARCHITECTURE.md` 早期说 One S“按键读不到、信号走协处理器 UART”，
  这是**操作失误导致的乌龙**：在 REPL 里重复调用 `initPy1()` 冲撞了已初始化的协处理器。
  2026-12-16 已用双通道 20Hz 采集实测推翻：One S 按键也是直读 GPIO（`key1..4.value()`），
  `isPressed()` 一致。详见 [`EXPLORATION_ONE_S_V18.md`](EXPLORATION_ONE_S_V18.md)。
- `EXPLORATION_2026.md` 早期用“原版 / STEM / C3 版”称呼三键板，容易和 One S 混淆；
  现在统一称为 **Alpha Pi Zero**。“STEM”只是第三方小智固件仓库名里沿用的叫法。
- 两块板的“按键问题”根因完全不同：
  - **Zero**：按键就是普通 GPIO，`PULL_DOWN`，按下=1；直读 `cb.keys[k].value()` 即可。
  - **One S**：按键是 `key1..4` 四个 `Pin`，直读 `value()`（高电平有效），`isPressed()` 一致；
    坑在于**别在 REPL 里重复 `initPy1()`**（开机固件已初始化过，重复会冲撞协处理器假死，需物理拔插）。
- 两块板的 VID/PID 相同，**一次只接一块板**，否则端口容易认错。
- `code/host/mp_serial.py` 会自动探测 `/dev/cu.usbmodemAlphaPi*`，但部署前仍建议用
  串口名和按键数再确认一次板型。

---

## 2. 基本情况与架构

Zero 与 One S 都已确认跑 MicroPython，并通过 USB 串口上传 `main.py`，但硬件分层完全不同。
Mini 同为 ESP32-C3、大概率也是 MicroPython 生态，但 REPL 尚未恢复，仍不能确认其上传方式。

```mermaid
flowchart TB
  subgraph Z[Alpha Pi Zero - 3 keys - ESP32-C3]
    H0[Host Python 3] -->|USB 115200| M0[MicroPython main.py]
    M0 --> L0[controlBoard / basic / hal]
    L0 --> G0[GPIO 10/1/3: A/B/C keys]
    L0 --> U0[UART1 to co-processor]
    U0 --> D0[5x5 LED matrix]
    U0 --> S0[Audio .dat playback]
  end
  subgraph O[Alpha Pi One S - 4 keys - ESP32-S2]
    H1[Host Python 3] -->|USB 115200| M1[MicroPython main.py]
    M1 --> L1[forNewPy1_241113.initPy1]
    L1 --> T1[ST7789 160x128 display]
    L1 --> B1[PWM buzzer GPIO21]
    L1 --> U1[UART TX3/RX0 to MCU]
    U1 --> K1[A/B/C/D keys]
  end
```

### 2.1 Zero 的文件与调用关系

- 上电运行 `main.py`；出厂内容是 `import ht_main; ht_main.start()`。
- 厂方模块：`controlBoard.mpy`、`basic.mpy`、`actuator.mpy`、`sensor.mpy`、`hal`。
- 点阵：`cb.led_show_string_async(DataStruct("HELLO").StringValue())`，异步滚动，调用后立刻返回。
- 按键：`cb.keys["A"].value()` 等，直读，不调用 `cb.Update()`。
- 声音：`cb.play("A.dat")`，播放板载私有格式音频。

### 2.2 One S 的文件与调用关系

- 板端程序一般以 `from forNewPy1_241113 import *` + `initPy1()` 开头。
- 厂方模块：`hal.mpy`、`machine_helper_one_s.mpy`、`peripheral_one_s.mpy`、
  `controlBoardOneS.mpy`、`forNewPy1_241113.mpy` 等；可读源码副本在 `code/firmware/`。
- 显示走 SPI(2) 31.25 MHz + ST7789；蜂鸣器走 GPIO21 PWM；按键走协处理器 UART。

---

## 3. 开发流程（通用）

> **环境规则（本机长期约定）**：每个项目都要用 `conda` 建自己的独立环境，
> **不要在 base 环境里 `pip install`**，也不要用系统 Python 直接装包，否则会污染 base、
> 引发依赖冲突。本项目环境名为 `alphapi`；下面的命令都在 `conda activate alphapi` 之后执行。
>
> ```bash
> conda create -n alphapi python=3.11 -y
> conda activate alphapi
> python -m pip install esptool   # 自带 pyserial，deploy/upload 脚本也能用
> ```
>
> 换一台机器或重开终端时，先 `conda activate alphapi` 再干活。

0. **准备环境**：按上面的规则创建并激活 `alphapi` 环境。
1. **认板**：看 USB 串口名和按键数量。三键 `/dev/cu.usbmodemAlphaPi2` 是 Zero；
   四键 `/dev/cu.usbmodemAlphaPi_ONES2` 是 One S。
2. **先备份**：动固件或长期运行前，先做全片 flash 备份（见第 6 节）。
3. **连串口**：`code/host/mp_serial.py` 以 115200 8N1 打开端口，提供 `raw_exec()` /
   `put_file()` / `get_file()`。
4. **进 raw REPL**：`Ctrl-C Ctrl-C` 停止程序 → `Ctrl-A` 进 raw REPL → 发送代码 →
   `Ctrl-D` 执行 → `Ctrl-B` 退出。
5. **部署程序**：
   - Zero：`python code/host/deploy_c3.py code/board/hello_keys_c3.py`
   - One S：`python code/host/deploy_game.py`（以及 `code/host/` 下其他 `deploy_*.py`）
6. **复位验证**：`import machine; machine.reset()`，观察启动横幅和是否有 Guru Meditation。
   Zero 的 `print()` 能直接回读；One S 的 `print()` 被固件重定向，可靠回读方式是
   抛出携带 Base64 数据的异常。
7. **传二进制**：音频等文件用 `python code/host/upload_file.py <本地文件> <板上文件名>`，
   它按 512 字节分块 base64 上传并逐块确认。**不要**用 `repr()` 一次性塞几十 KB，
   会把 raw REPL 冲垮，只能拔插 USB 恢复。
8. **短时测试**：按键探测脚本限时运行（如 60 秒）；不要常驻高频轮询 `cb.Update()`。

---

## 4. 开发示例

### 4.1 Zero：HELLO 一直滚 + A/B/C 发音

完整源码见 [`code/board/hello_keys_c3.py`](code/board/hello_keys_c3.py)。核心形态：

```python
import time, controlBoard as cb
from basic import DataStruct

cb.led_show_string_async(DataStruct("HELLO").StringValue())
prev = tuple(cb.keys[k].value() for k in ("A", "B", "C"))

while True:
    time.sleep_ms(100)                       # 约 10 Hz
    cur = tuple(cb.keys[k].value() for k in ("A", "B", "C"))
    for i, k in enumerate(("A", "B", "C")):
        if cur[i] == 1 and prev[i] == 0:     # 上升沿 = 按下
            cb.play({"A": "A.dat", "B": "B.dat", "C": "C.dat"}[k])
    prev = cur
```

要点：异步滚动不阻塞主循环；直读 GPIO 绕开 `Update()` 长期调用导致协处理器假死的问题。

### 4.2 One S：安全的画屏方式

```python
from forNewPy1_241113 import *
initPy1()

tft.fill_rect(0, 0, 160, 14, 0x000000)
showStringWithXY(3, 3, "hello")   # 不要直接调 tft.text()，会 Guru Meditation
```

坐标要先 `int()`，否则报 `can't convert float to int`。

---

## 5. 刷固件教程

> 两块板固件不通用。**刷机前先备份，一次只接一块板。**

### 5.1 Alpha Pi Zero（C3 三键板）

- 社区小智 AI 固件：`github.com/shj4588/AlphaPi-STEM-XIAOZHI`，V2.4.16。
  仓库名沿用“STEM”，实际用于这块三键点阵板。
- 刷法：Chrome / Edge 打开网页刷机器 `AlphaPi_Xiaozhi_Flasher_V2.4.16.html`，
  串口 115200，分文件模式保留 NVS；失败就重新插拔 USB 重试，**不用按 BOOT**。
- 自编译：Arduino ESP32 core **2.0.14**（不要升 3.x），分区选 Huge APP 3MB No OTA。
- 功能：按住 C 说话、5×5 点阵显示、小智官方/本地服务器切换、语音点歌等。

### 5.2 Alpha Pi One S（S2 四键板）

- 4in1（现称 5合1）固件：`github.com/mastomato/AlphaPi-OneS-4in1`，
  v2.1.1（2026-11-23），含小智 + 4 个离线游戏 + 网络收音机 + 倒计时/秒表 + 节拍器，
  基于 `78/xiaozhi-esp32`、LVGL 9。发布页 `.../releases/tag/v2.1.1`。
- 硬依赖 **2MB PSRAM**（One S V1.8 具备）；网络收音机内置 54 台，只吃 MP3 直链，
  AAC/HLS 不支持；电台存在 NVS `desk_radio/list`，最多 64 台 / 3800 字节。
- 刷法：`flash_cli.py --mode app`（只写 app 到 0x20000，保留配置）或
  `--mode full`（整片 8MB，清空配置）；进下载模式要**按住 BOOT 上电**，
  刷完必须 OFF→ON 硬重启。ESPF `esptool>=5,<6`。
- 手机连热点 `AlphaPi-Desk`（无密码）→ `192.168.4.1` 可配 Wi-Fi / 电台 / 天气 / 按键。
- 注意：虾哥 `shj4588/AlphaPi-STEM-XIAOZHI` 是给 **Zero/STEM（C3）** 的，
  **不要刷到 One S**；One S 的小智就在上面的四合一固件里。

### 5.3 只是改程序，不需要整片刷

日常 MicroPython 开发只需覆盖板子上的 `main.py` 并复位，见第 3 节部署命令。

---

## 6. 恢复 / Restore 固件方法

> 前置条件：esptool 装在**本项目独立的 conda 环境 `alphapi`** 里，
> 绝不装进 conda base，也不装进系统 Python：
> ```bash
> conda create -n alphapi python=3.11 -y
> conda activate alphapi
> python -m pip install esptool
> ```
> 下面的命令统一在 `conda activate alphapi` 之后用 `python -m esptool` 调用。
> 本机已按此方式建好该环境（`/opt/anaconda3/envs/alphapi`），验证 `pip check` 无冲突，
> base 环境未安装 esptool。

### 6.1 完整备份

```bash
# Alpha Pi Zero
python -m esptool --port /dev/cu.usbmodemAlphaPi2 --chip esp32c3 \
  read-flash 0x0 0x400000 zero_full_4MB.bin

# Alpha Pi One S（注意：V1.8 实测是 8MB Flash + 2MB PSRAM，所以读 0x800000）
python -m esptool --port /dev/cu.usbmodemAlphaPi_ONES2 --chip esp32s2 \
  read-flash 0x0 0x800000 ones_full_8MB.bin
```

本机实际保留过 Zero 的 `alphapi_c3_full_4MB.bin`、`alphapi_c3_safe.bin` 等镜像，
以及 One S V1.8 的 `alphapi_one_s_v18_full_8MB.bin`（2026-12-16，MD5 `03c4217dab2c18eb3ad6f8c10a9d7c4a`），
因体积较大未纳入本仓库。

> **One S V1.8 实测身份**：`esptool flash-id` 读到 ESP32-S2R2 rev1.0、240MHz、
> 8MB Flash（Quad）、内嵌 2MB PSRAM；USB 产品名 `AlphaPi_ONES`，
> VID/PID `0x2f4e/0x0104`。这解释了为什么 4in1 / 小智这类吃 PSRAM 的固件能在它上面跑，
> 而没有 PSRAM 的 Zero 不行。

> **故障排查：`Failed to connect to ESP32-C3: No serial data received`**
>
> 这不是 Python / esptool 的问题，而是板子这边完全没回数据：
> 1. **拔插一次 USB 线**（等 3～5 秒），Zero 进入下载模式不需要按 BOOT。
> 2. 确认没有别的程序占用串口（串口监视器、REPL、另一个终端）：`lsof /dev/cu.usbmodemAlphaPi2` 应无输出。
> 3. 用 `/dev/cu.*` 而不是 `/dev/tty.*`；不要用 sudo。
> 4. 仍不行可加 `--no-stub` 或 `--before default-reset --after no-reset` 重试。
> 5. 若连 REPL 也完全无回显，说明协处理器已假死（长期高频 `Update()` 或异常传输会触发），
>    只能物理拔插 USB 恢复——本次 22:56 的备份失败即属此类。
>
> 另：esptool 5.x 的子命令用连字符（`read-flash` / `write-flash`），
> 旧写法 `read_flash` 会提示 `Deprecated`，但警告本身不影响执行。

### 6.2 从备份恢复整片

```bash
python -m esptool --port <串口> --chip <esp32c3 或 esp32s2> \
  write-flash 0x0 <备份镜像.bin>
```

One S V1.8 实测可用（2026-12-16，恢复官方固件）：

```bash
python -m esptool --port /dev/cu.usbmodemAlphaPi_ONES2 --chip esp32s2 --no-stub \
  --baud 460800 --before no-reset --after hard-reset \
  write-flash 0x0 alphapi_one_s_v18_full_8MB.bin
```

- 必须带 `--no-stub`（stub 上传会 `Failed to start stub flasher`）；失败后串口无响应时物理 OFF→ON。
- 擦除约 30 秒、写入约 4 分 53 秒，输出 `Hash of data verified.` 即写入正确。
- 写完后 `Hard resetting via RTS pin...` 未必真正重启，需手动把电源开关 OFF→ON；
  重启后回到出厂 MicroPython 官方固件（此前部署的 main.py 与音频文件被清空）。

如果板子状态很乱，可先 `erase-flash` 再写回整片备份（会恢复 NVS/校准数据）。

### 6.3 只恢复应用

如果硬件和固件没坏、只是 `main.py` 写坏了：

```bash
python code/host/deploy_c3.py code/board/hello_keys_c3.py
```

Zero 曾因 `Update()` 高频/长期调用导致协处理器假死，最终靠写回修改后的整片镜像救回；
本仓库的 `code/board/main_safe_c3.py` 是不调用 `Update()` 的安全待机版本。

---

## 7. 注意事项清单

- **Zero 不要常驻轮询 `cb.Update()`**：短时探测可以，长期调用会让协处理器假死，需拔插 USB。
  用直读 `cb.keys[k].value()`。
- **HELLO 滚动要异步**：`led_show_string_async()` 调用即返回；每 3.5 秒重触发一次即可无限滚。
- **音频格式很挑**：板载播放只认 8bit unsigned / 22050 Hz / mono / `fmt` chunk=18 /
  data 偏移 46 / 无 LIST 块。普通 16bit WAV 会播成摩托车噪音。
- **音量调整**：8bit 以 128 为静音中心，改 `v = 128 + (x - 128) * gain`；从原始 raw 一次算到位，
  不要对已放大数据重复乘。
- **TTS 音色差异**：`news_f` 直接读字母 “A/B/C” 是干净单音节；`girl_real` 会读成双音节，
  需换成中文谐音字。
- **大文件分块传**：用 `upload_file.py`，不要一次性 `repr()` 大字符串。
- **One S 的坑**：`tft.text()` 会崩；坐标用 `int()`；按键在独立串口程序里读不到是已知限制。
- **刷机安全**：先备份、一次只接一块板、确认芯片型号和端口，再写 flash。

---

## 8. 目录导览

| 路径 | 内容 |
| --- | --- |
| `REPORT.md` | One S 的移植探查报告（英文），含按键诊断证据 |
| `EXPLORATION_2026.md` | Zero 的完整探索记录，含按键破解、TTS、音频、滚动显示，以及 4.9 节 ESP32-C3 Super Mini 上板实测 |
| `kids-science/esp32-c3-supermini-for-beginners.md` | 面向小学生的**基础板科普**：ESP32 发展简史、引脚定义、常用命令、刷固件、联网、供电与 Alpha Pi 来源；4.6 节列有本板逐条实测清单 |
| `kids-science/zero-for-beginners.md` | 面向小学生的 Zero 入门科普（含四课与按键连线答疑；开篇第零节先讲基础板与来龙去脉） |
| `kids-science/zero-for-beginners-teacher-guide.md` | 上面 Zero 科普的**教师版备课手册**：课程总纲与学情、**旧板状态判定（要不要刷固件）**、逐课教案与话术、术语正式解释、意外情况全景、评估量规、打印用速查卡 |
| `kids-science/one-s-for-beginners.md` | 面向小学生的 One S 入门科普（彩屏 HELLO、四键发声、刷小智/收音机四合一固件；开篇第零节先讲基础板与 ESP32-S2 的分支） |
| `kids-science/one-s-showcase.md` | One S 的游戏展示短文 |
| `kids-science/*.svg` | 科普文配套插图；基础板：`esp32-c3-supermini-board.svg`；Zero 第 3 课：`ir-rgb.svg`；One S 专属：`one-s-board-map.svg`、`deploy-ones-flow.svg`、`flash-firmware.svg` |
| `code/ARCHITECTURE.md` | One S 代码分层与数据流 |
| `code/board/` | 各板端程序；Zero：`hello_only_c3.py` / `hello_keys_c3.py` / 第 3 课三步 `ir_step1_c3.py`、`ir_step2_c3.py`、`ir_rgb_c3.py`；One S：`hello_display_ones.py` / `hello_keys_ones.py` / `main_safe_ones.py` |
| `code/host/` | 串口、部署、分块上传等主机工具；One S 部署用 `deploy_ones.py`（自动备份原 main.py） |
| `code/firmware/` | One S 厂方可读固件副本 |
| `code/firmware_bin/` | Zero 厂方 `.mpy`（`controlBoard/basic/actuator/sensor`）+ 探索中后期镜像 `alphapi_c3_running_backup.bin`、`alphapi_c3_safe.bin` |
| `firmware_bin/` | Zero 最早两份整片镜像：`alphapi_c3_full_4MB.bin`（首次备份）、`alphapi_c3_patched.bin`（仅改 36 字节禁用 `demo07`）；另有 `supermini_arduino_factory_4MB.bin`（Super Mini 出厂 Arduino 固件完整备份，用于还原） |
| `alphapi_zero_full_4MB.bin` | 2026-12-15 23:05 手工备份的当前整片（含 `hello_keys` 应用与 A/B/C 音频），未入库 |
| `audio/` | Zero 的音频素材与中间文件：A/B/C 字母音、`welcome.dat`（"你好呀，欢迎欢迎"）及其 wav/u8 中间文件 |
| `tools/make_voice.py` | 把一句话做成板载声音卡片（TTS 合成 → 22050Hz/8bit → 46 字节头 → 可选上传） |
| `tools/wifi_setup.py` | 一键给 ESP32-C3 Super Mini 设 Wi-Fi：运行后输入名称与密码，脚本经 USB 串口直接让板子联网并对时；连不上会翻译状态码、列出可见 AP；密码只在内存里，不写文件、不进 git |
| `images/` | 板子照片与 One S 游戏截图（`07` One S、`08` Zero、`19~21` ESP32-C3 Super Mini 正面/芯片/背面） |

全程未接触、未上传任何本机机密或敏感信息。
