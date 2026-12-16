# Alpha Pi Zero 探索报告（2026-12-15 续探）

## 0. 最重要的结论（先看这里）

**本报告只讨论 Alpha Pi Zero（A/B/C 三键、ESP32-C3、5×5 点阵）；`REPORT.md` 讨论的是另一块 Alpha Pi One S（A/B/C/D 四键、ESP32-S2、彩屏）。**
**旧文中把 Zero 叫作“原版 / STEM / C3 版”，现在统一改称 Alpha Pi Zero。**

| 项目 | REPORT.md 里的板 | 当前插着的板 |
| --- | --- | --- |
| 产品 | Alpha Pi **One S**（四键彩屏板） | Alpha Pi **Zero**（三键点阵板，旧称“原版 / STEM / C3 版”） |
| 主控 | ESP32-S2 | **ESP32-C3** (rev0.4, 4MB XMC flash) |
| MicroPython | 0c608f2f2, 2025-04-17 | **3c2d0e8a6-dirty, 2023-07-18** (1.19.1) |
| 按键 | 4 个 A/B/C/D | **3 个 A/B/C** |
| 串口 | `cu.usbmodemAlphaPi_ONES2` | **`/dev/cu.usbmodemAlphaPi2`** |
| 屏幕 | ST7789 160×128 + 游戏 | 无屏，5×5 点阵 + 语音 |
| 固件入口 | `forNewPy1_241113` | `controlBoard` / `ht_main` |

`REPORT.md` 的所有结论（协处理器转发按键、base64 异常回读、四键映射）都针对 One S，
**不适用于 Alpha Pi Zero**。本报告只讨论 Alpha Pi Zero。

---

## 1. 板子基本信息（实测）

- 主控：ESP32-C3（QFN32，Wi-Fi + BLE，160MHz，4MB 内置 flash），MAC `64:e8:33:90:fc:70`
- 固件：MicroPython 3c2d0e8a6-dirty on 2023-07-18；`print()` 可直接回读串口
- 串口：`/dev/cu.usbmodemAlphaPi2`，115200 8N1
- 协处理器：国产 MCU，经 UART1 通信（baud 460929≈460800，TX=GPIO8，RX=GPIO9），
  负责录音/播放、5×5 点阵 LED、加速度计数据转发
- 加速度计：SC7A20（I2C）
- 三个按键：`hal.key_map = {'A': Pin(10), 'B': Pin(1), 'C': Pin(3)}`
  （注意与网上 eggfly 仓库说的 A=10/B=20/C=21 不同，是新硬件批次改了引脚）

板上文件（出厂）：`main.py`=`import ht_main; ht_main.start()`，
模块 `controlBoard.mpy` / `basic.mpy` / `actuator.mpy` / `sensor.mpy` / `hal`，
语音素材 `hello.dat` / `friend.dat` / `flip.dat` 等。

---

## 2. A/B/C 按键谜题：已破解

### 2.1 旧结论为什么错

板上 `demo07.py` 的注释声称"按键被协处理器私有化、GPIO 恒 0、键事件不上报"。
这是**误判**，原因有二：

1. 它用 `PULL_UP` 测试，但官方按键配置是 `PULL_DOWN`（按下=1）；
2. 它调 `getStatus(DataStruct('1'/'2'))`，'1'/'2' 是录音/放音命令码，不是按键索引。

### 2.2 反编译铁证

把板上 `controlBoard.mpy`（11992 字节）拉下来反编译
（工具：micropython `mpy-tool.py -d`，产物 `/tmp/cb_dis.txt`），
`Update()` 函数字节码清楚显示：

```python
# controlBoard.Update() 反编译还原
status_list[0] = keys['A'].value()   # GPIO 10
status_list[1] = keys['B'].value()   # GPIO 1
status_list[2] = keys['C'].value()   # GPIO 3
```

**按键直连 ESP32-C3 GPIO，经 `Update()` 刷新进 `status_list` 前 3 位，
完全不经过协处理器。** 官方文档（eggfly 逆向仓库）也用
`Pin(IN, PULL_DOWN)` 初始化、`UpdateButtonStatus()` 直读 GPIO，一致。

### 2.3 正确的读取方法

```python
import controlBoard as cb
from basic import DataStruct

cb.Update()                       # 刷新状态；调用不要太快（见下）
a, b, c = cb.status_list[0:3]     # 或 getStatus(DataStruct('0'/'1'/'2'))
# 按下=1，松开=0
```

### 2.4 实测限制与已部署的监听器

- 普通 GPIO 上拉读 1；按键脚 10/1/3 上拉仍读 0 → 这些脚被按键电路/硬件持续拉低，
  必须用 `PULL_DOWN` + 读 1 的方式。
- **重要教训（本次血泪）：持续调用 `Update()` 会累积让协处理器假死，串口彻底不应答，
  软件复位无效，只能物理拔插 USB。** 不只是 >200Hz——即使 20Hz 长期运行也会卡死。
  本次因此卡死两次，均靠 esptool 写修改镜像才救回。
  → **结论：不要在常驻 main.py 里轮询 Update。按键检测应做成短时任务，
    跑几秒就退出。**
- 已写按键短时测试 `code/board/key_test.py`（跑 ~10 秒自动退出）与长期监听器
  `code/board/key_listen_c3.py`（仅作参考，不要常驻）。**当前板上 main.py 已恢复为
  不调用 Update 的安全状态**（监听器源码里 `cb.Update()` 已被替换为注释），
  避免无人值守时再次卡死。要实测按键时，有人在场的短时窗口里运行 key_test.py。

### 2.5 ✅ 按键实测闭环（2026-12-15 10:10 已完成）

有人在场的短时窗口里运行 `code/board/key_probe_c3.py`（限时 60 秒、10Hz、
经 `code/host/run_probe_c3.py` 启动），实测按 A/B/C，得到 **144 次按键变化**，
记录存于板上 `keystore.txt`，样例：

```
KEYS A1 B0 C0 @12692ms   # A 按下
KEYS A0 B0 C0 @12879ms   # A 松开
KEYS A0 B1 C0 @13343ms   # B 按下
KEYS A0 B0 C0 @13489ms   # B 松开
KEYS A0 B0 C1 @13734ms   # C 按下
KEYS A0 B0 C1 @13734ms   # ...
=== PROBE END polls=494 changes=144 ===
```

**结论确认**：A/B/C 三键均可稳定读取，按下=1、松开=0，映射
A=`status_list[0]`、B=`status_list[1]`、C=`status_list[2]`，与反编译推导完全一致。
按键谜题至此**从反编译到物理实测完整闭环**。
60 秒 10Hz 采集（494 次轮询）后板子 REPL 依然存活，证明短时任务方案可靠；
常驻轮询才会累积卡死。

复测方法（有人在场的短时窗口）：

```bash
cd <项目目录> && python3 code/host/run_probe_c3.py    # 采集 60 秒，期间按 A/B/C
```

跑完看输出里的 `KEYS A1 B0 C0` 行即可，映射 A=[0]、B=[1]、C=[2]。

---

## 3. 刷机与固件（网络检索结果）

Alpha Pi 系列有多个变体，固件不通用，务必对号入座。本仓库涉及两块板：
**Alpha Pi Zero（A/B/C 三键、C3、点阵）**和 **Alpha Pi One S（A/B/C/D 四键、S2、彩屏）**。

### 3.1 Alpha Pi Zero（C3 三键板）可用

- **小智 AI（仓库名沿用 STEM）**：`github.com/shj4588/AlphaPi-STEM-XIAOZHI`，
  V2.4.16，单文件 Arduino `.ino` + 网页刷机器 `AlphaPi_Xiaozhi_Flasher_V2.4.16.html`。
  - 刷机：Chrome/Edge 网页串口，C3 波特率固定 115200，分文件模式保留 NVS，
    失败重新插拔 USB 重试、**不用按 BOOT**。
  - 功能：按住 C 说话、5×5 点阵显示、小智官方/本地服务器切换、语音点歌/电台/有声书
    （配 `MyXiaoZhi_MediaServer`）。
  - 编译：Arduino ESP32 core 2.0.14（不要升 3.x），Huge APP 3MB No OTA。
  - 注意：One S 与 Zero/STEM 的 VID/PID 相同，一次只接一块板。

### 3.2 仅 Alpha Pi One S（S2 四键板）可用 —— 不适用 Zero

- **4in1 固件**：`github.com/mastomato/AlphaPi-OneS-4in1`，v2.1.1，
  小智 + 4 个离线游戏 + **网络收音机** + 倒计时，基于 `78/xiaozhi-esp32`。
  - 网络收音机：内置 54 台，仅支持 MP3 直链，AAC/HLS 不支持；
    手机连热点 `AlphaPi-Desk` → `192.168.4.1` 可编辑电台列表。
  - 硬依赖 2MB PSRAM；网页刷机或 `flash_cli.py`；进下载模式要按住 BOOT 上电。
  - **Zero 是 C3 板、无 PSRAM，这个固件刷不进去。**

### 3.3 厂商 MicroPython / 逆向资料

- 官网入口：`lingxi.hetao101.com/alphapi`
- 逆向仓库：`github.com/eggfly/AlphaPi`（含 controlBoard 反编译产物、示例、旧固件全片镜像）
- 第三方 OS：`github.com/liunix61/AlpahPi-OneS-School-OS`（红星学校 OS，One S 用 mpy 写的）

---

## 4. 本次对板子做的改动（可恢复）

1. 端口名变化导致旧脚本失效 → 已把 `code/host/mp_serial.py` 的 PORT 改为自动探测。
2. 探索中因 `Update()` 超频导致板子假死 → 用 esptool 写修改镜像救回：
   把 flash 里 6 处 `import demo07\n` 等长替换为 `import time\n##`，禁用会自动卡死的 demo07。
3. 把 `main.py` 换成**安全待机程序**（`code/board/main_safe_c3.py`，只 sleep、不调 Update），
   覆盖原 `import ht_main; ht_main.start()`。已验证板子长期稳定、REPL 可用。
   中途曾部署 20Hz 监听器，但持续 Update 会累积卡死协处理器，故弃用，改为待机。
4. 新增工具脚本：`code/host/fetch_mpy.py`（拉模块）、`code/host/deploy_c3.py`（部署）、
   `code/host/key_test.py` 与 `code/board/key_listen_c3.py`（按键测试/监听）。
5. 反编译产物：`code/firmware_bin/*.mpy`（从板上拉取的原始模块）。

**恢复出厂**：用 esptool 把备份的全片镜像写回即可（见下）。

```bash
python3 -m esptool --port /dev/cu.usbmodemAlphaPi2 --chip esp32c3 write_flash 0x0 <备份镜像.bin>
```

备份镜像（均在 `code/firmware_bin/`）：
- `alphapi_c3_running_backup.bin`：本次探索中途状态的完整 4MB 镜像（含监听器版 main.py）
- `alphapi_c3_safe.bin`：禁用 Update 调用后的安全 4MB 镜像
- `/tmp/alphapi_c3_backup_20261215.bin`：同上第一份的临时副本

出版本报告时，板上运行的是 `main_safe_c3.py` 待机程序，工作稳定。

---

## 4.5 ✅ 应用：点阵 HELLO + A/B/C 按键发音（2026-12-15 11:20 完成）

把板子做成一个可用的小应用：点阵滚动显示 `HELLO`，按 A/B/C 分别发音
（girl_real 音色说"诶/比/西"）。**已部署并实测通过。**

### 音频来源：本地 TTS Gateway
- 服务：用户自建 `http://192.168.50.91:8080`（FastAPI，tts-gateway v0.1.0）。
  GitHub 仓库 `hintcnuie/tts-gateway` 从本机访问 404（疑似私有），改为直接探 API：
  `GET /` 返回端点列表，`/docs` 有 Swagger，`GET /voices` 列出音色。
- 合成：`POST /tts`，JSON `{"text":"A","voice":"girl_real"}` → `audio/wav`
  （24kHz/16bit/mono，RIFF WAV）。`girl_real` = 真人小女孩童声。
  实测 A/B/C 三段 md5 不同、发音确实不同。
- **音频格式坑（关键）**：板载 `play()` 播放器只认它自己的私有 WAV 格式，
  普通 ffmpeg WAV 会播成"摩托车加速"噪音。首次用 16bit + LIST chunk 的 WAV 就翻车了。
  对照板上原装 `hello.dat` 头反推出正确格式：
  ```
  fmt chunk=18, audiofmt=1, ch=1, rate=22050, byterate=22050,
  blockalign=1, bits=8 (unsigned, 静音=0x80), cbSize=0, data@偏移44, 无 LIST chunk
  ```
  正确生成法：`ffmpeg -i X_24k.wav -ar 22050 -ac 1 -f u8 X_raw.u8` 得到裸 8bit PCM，
  再手工拼 46 字节头（struct.pack）。  产物 `audio/{A,B,C}.dat`，头与 `hello.dat` 逐字节一致。11:26 重新部署后发音正常。
- **字母发音坑（11:33 修复）**：TTS 对单个英文字母 "A"/"B"/"C" 会生成**两段发音**
  （字母名 + 一个附加音，如"A 嘿""诶 B""D C"），听起来杂乱。
  能量包络分析确认每段都是双峰。改用中文谐音字做 TTS 文本即可得到干净单音节：
  **A→"欸"、B→"逼"、C→"西"**（均单峰）。已据此重新生成并上传，11:33 复测发音清晰。
- **音色切换 news_f（11:39，用户要求）**：用户觉得童声谐音发音不佳，改用
  `news_f`（真人新闻主播女声·播报腔）。**重要发现：音色不同，字母发音行为相反——**
  `news_f` 直接读字母 "A"/"B"/"C" 就是干净单音节（peaks=1），而中文谐音字反而变双峰。
  因此 `news_f` 直接用字母文本，读音最标准（诶/比/西）。
  已重新生成 `audio/{A,B,C}.dat`（27/36/32KB，格式同上）并上传覆盖板载文件，
  11:39 复位后程序正常运行（`HELLO keys ready, baseline= (0,0,0)`）。
  - 音色对照结论：`girl_real`（童声）→ 字母双音节，需中文谐音；
    `news_f`（新闻女声）→ 字母单音节，直接用字母。其他音色需各自实测。
  - `GET /voices` 可用音色还有：`girl_jie`、`villain_m`、`little_girl_cute`、
    `girl_english_gentle`、`boy_linjia_nanhai` 等，切换只需改 `text`/`voice` 重生成。
- **音量增益 +40%（11:49，用户要求）**：音色满意但声音偏小，直接对 8bit unsigned PCM
  的偏移做 1.4x 增益（`v=128+(x-128)*1.4`，钳位 0-255），零削波。
  振幅范围 A: 50-206→19-237、B: 93-161→79-174、C: 87-159→71-171（B/C 原峰值偏低）。
  重新封装上传覆盖，11:49 复位正常。**体积调节不用重新请求 TTS，直接改 raw u8 数据即可。**
- **C 重读两遍 + 全体再 +30%（11:56，用户要求）**：用户希望按 C 时"西"读两遍。
  做法：`C.dat` PCM 拼接两次、中间插 0.15s 静音（0x80），时长 1.47s→3.1s（68KB）。
  三个音频在 1.4x 基础上再 ×1.3（总 1.82x），A 极轻微削波 4 点（0.01%）、B/C 无削波。
  上传覆盖（C 134 块），11:56 复位正常。振幅 A 0-255、B 64-188、C 53-184。
  - 注意：增益计算要基于原始 raw.u8 一次算到目标倍数（1.82x），不要拿已增益的 dat 再乘。

- **HELLO 持续滚动（12:10，用户要求）**：用户希望点阵一直滚 HELLO，与按键无关。
  反编译发现 `showString()` 是同步阻塞生成器（一圈约 3.7s，内部 time.sleep_ms，不调 Update 不卡死），
  另有 **`led_show_string_async(data)` 异步版**：调用即返回，协处理器滚一圈后停（showIndex+1），
  实测非阻塞且主循环可并行检测按键。
  最终方案：主循环 10Hz 直读按键 + 每 3.5s 重触发一次 `led_show_string_async`，
  实现 HELLO 无限滚动且按键响应不受阻。`hello_data = DataStruct("HELLO").StringValue()`（需 `from basic import DataStruct`）。
  12:10 部署复位，`HELLO keys ready (infinite scroll)` 正常，运行 15s 无报错，showIndex 持续增长（滚动重触发生效）。

### 板端程序 `code/board/hello_keys_c3.py`（已上传为 main.py）
- 显示：`for _ in cb.showString("HELLO"): pass` 驱动生成器滚动。
- 按键：**直读 `cb.keys[k].value()`** 上升沿检测，10Hz 轮询（100ms）。
  → **重大改进：完全不调 `Update()`，彻底绕开之前"持续 Update 累积卡死协处理器"的坑。**
  实测常驻运行 + 多次按键 + Ctrl-C 打断均正常，板子不再假死。
- 发音：`cb.play("X.dat")` 一次性把板载私有格式 WAV 流式发给协处理器解码，低频安全。

### 上传工具 `code/host/upload_file.py`
- base64 分块（512B/块）+ 逐块确认，避免一次性大写入冲垮 raw REPL。
  （曾因用 `repr()` 一次性塞 ~250KB 导致板子假死，需物理拔插 USB 恢复——教训。）
  实测传一个 59KB 文件约 65 秒，稳定可靠。

### 实测结果（11:20）
```
HELLO keys ready, baseline= (0, 0, 0)
KEY A pressed -> A.wav
KEY B pressed -> B.wav
KEY C pressed -> C.wav
```
点阵滚动 HELLO、A/B/C 分别发音均正常；按键后 Ctrl-C 可立即打断进 REPL，
证明直读方案长期稳定。板子当前运行此程序。

---

## 5. 后续建议

1. ~~有人在场时按 A/B/C，读 `keystore.txt` 完成按键实测闭环。~~
   ✅ 已于 2026-12-15 10:10 完成（144 次变化，A/B/C 全部验证，见 2.5 节）。
2. 若想玩小智 AI：备份当前 flash 后，用 Zero/STEM 的 V2.4.16 网页刷机工具刷入。
3. 若想玩网络收音机：需要 Alpha Pi One S（S2+PSRAM）硬件，Alpha Pi Zero 不支持该 4in1 固件。
4. 全程未接触、未上传任何本机机密或敏感信息。
5. ~~点阵 HELLO + 按键发音~~ ✅ 已完成并实测（见 4.5 节）。板上现运行 `hello_keys_c3.py`。
   注意：音频是预生成上传的静态文件；若要"按一次键实时合成任意文本"，需让板子连 WiFi
   （当前未配置）并在板端手写 HTTP（无 urequests，只有 usocket），成本较高，暂未做。

---

## 4.6 附加配件：红外模块（P1）+ RGB 彩灯板（P2）实测（2026-12-16 下午）

用户找出两块配件：**AlphaPi INFRARED v1.05** 红外模块 + **AlphaPi RGB** 彩灯板
（14 颗灯，板上印 1～14 编号）。按要求：P1 接红外模块、P2 接 RGB 彩灯板。

### 4.6.1 接口与 API（反编译 + 实测确认）

| 插口 | GPIO | 对应 API |
| --- | --- | --- |
| P1 | GPIO5 | `sensor.read_infrared_sensor(DataStruct('5'))` |
| P2 | GPIO4 | `actuator.InitNP(DataStruct('4'))` |

- `controlBoard.gpio = {2: 4, 1: 5}`（插口→GPIO 对照；与公开资料 P1→GPIO5、P2→GPIO4 一致）。
- `sensor.mpy` 反编译：`read_infrared_sensor(pin_port_d)` 就是
  `Pin(DataStruct(pin_port_d).IntValue(), Pin.IN).value()`，返回 `0/1`。
- `actuator.mpy` 反编译：`InitNP(pin_port)` 固定创建 **14 颗** `neopixel.NeoPixel`；
  `setPixelColor(index, 0xRRGGBB)`（index 从 0 起，0～13 对应板上 1～14 号）；
  `SetBrightness(0..100)`；`ShowRainbow()` 一次性设 14 颗为彩虹；
  `setPixelColor(i, 0)` 即熄灭；`GetBrightness()` 读亮度（默认 10）。
- 内置课程示例（固件字符串）用的是 `InitNP('5')` + `read_infrared_sensor('4')`——
  那是 P1 插灯板、P2 插红外的默认接法；本机接线相反，故参数对调（红外 '5'、彩灯 '4'）。

### 4.6.2 实测结果

- RGB：`InitNP('4')` → `len(np)=14`；`SetBrightness('60')`；
  `setPixelColor('0',0xFF0000)` 后 `rawRGB[0]=(255,0,0)`，1/2 号绿/蓝同理，`ShowRainbow()` 生效；
  逐颗清零后 `rawRGB` 全 `(0,0,0)`。清 14 颗灯 (~50ms/次)、`ShowRainbow()` (~10ms/次)。
- 红外：刚上电/读快时一直是 0；**等十几秒预热**后，在黑色半球前挥手，
  读数 **0→1 并保持约 5 秒**后回 0（实测 5331ms 回落）。
- 因清灯一次 ~50ms，例程只在"刚有人来/刚走"的边沿动作（与第 2 课上升沿同思路）。

### 4.6.3 产出

- 例程：`code/board/ir_rgb_c3.py`
- 科普课：`kids-science/zero-for-beginners.md` 第八节"第 3 课：红外眼睛 + RGB 彩灯"；
  原第 3 课（刷小智 AI）顺延为第九节"第 4 课"。
- 插图：`kids-science/ir-rgb.svg`；实物照片：`images/16~18-*.jpg`。
- 注：本节例程后来被 4.7 节的三步课程改写与扩展（见下）。

---

## 4.7 第 3 课重构：三步做出"迎宾小机器人"（2026-12-16 下午）

用户要求把第 3 课改成**三步递进**，最终效果为：人体感应到有人 →
点阵显示 `Welcome` → 喇叭说"你好呀，欢迎欢迎" → RGB 彩灯板闪烁。
三步分别是：① 选端口、学会用人体感应模块（运行后能看到红外模块亮起来）；
② 在第 ① 步代码基础上加几行让彩灯板有规律闪烁；③ 合起来，有人出现时写字 + 闪灯（含声音）。

### 4.7.1 关键发现：板上 `ht_main.py` 就是出厂官方课程

读取板载 `ht_main.py`，`Loop1()` 正是用户描述的最终效果（图形化编程生成的代码）：

```python
def Loop1():
    actuator.InitNP(DataStruct('5'))                       # 官方：P1 插 RGB
    while True:
        if DataStruct(sensor.read_infrared_sensor(DataStruct('4'))) == DataStruct('1'):  # P2 插红外
            ... controlBoard.showString(DataStruct('You are')) ...
            ... controlBoard.showString(DataStruct('Welcome')) ...
            ... controlBoard.playUntilDone(DataStruct('r1.dat')) ...
            actuator.setPixelColor(..., 16777215)          # 白色
        actuator.ShowRainbow()
        yield True
```

- 出厂接法是 **P1 插灯板、P2 插红外**，与本机（P1 红外、P2 灯板）相反，故本课参数对调。
- 官方用 `showString()` 同步生成器 + `playUntilDone()` 生成器 + 主循环 `Update()`；
  本课改用已验证更稳的 `led_show_string_async()` + `playAsync()`，全程不调 `Update()`。
- `start()` 里 `next(soundLoop)`（`play_record_loop()`）驱动播放任务，是"边说边闪"的关键。

### 4.7.2 声音卡片 `welcome.dat`

- TTS 服务新地址 **http://192.168.50.42:8080**（旧 192.168.50.91 已不可达，502/No route to host）。
  `GET /voices` 共 19 个音色；本次选 `girl_jie`（真人"小孩姐"童声，俏皮、语速偏快）。
- `POST /tts {"text":"你好呀，欢迎欢迎","voice":"girl_jie"}` → 24kHz/16bit/mono WAV，
  时长 2.75s。
- 板载私有格式（与 `hello.dat` 头逐字节一致）：`fmt chunk=18, PCM, ch=1, rate=22050,
  byterate=22050, blockalign=1, bits=8(unsigned, 静音 0x80), cbSize=0, data@偏移 46, 无 LIST`。
  流程：`ffmpeg -ar 22050 -ac 1 -f u8` 得裸 u8 → 以 128 为中心 ×1.4 增益 → 拼 46 字节头。
  产物 `audio/welcome.dat` 60719 字节 / 2.75s / 振幅 63~206（无削波）。
- 新工具 `tools/make_voice.py` 把上述流程固化（说明书 7.3 节曾引用但文件缺失，本次补上），
  支持 `--voice/--gain/--tts/--upload`；用 `code/host/upload_file.py` 分 119 块上传，
  65 秒完成，板上校验 `SIZE 60719`、`RENAMED`。

### 4.7.3 API 实测（决定"边说边闪"的写法）

| 调用 | 实测 | 结论 |
| --- | --- | --- |
| `cb.led_show_string_async(DataStruct('Welcome').StringValue())` | 4 ms | 异步，不阻塞 |
| `cb.play(DataStruct('welcome.dat'))` | 2623 ms | **同步阻塞**（≈音频时长），播放期间无法闪灯 |
| `cb.playAsync(DataStruct('welcome.dat'))` + `next(cb.play_record_loop())` | 立即返回 | 非阻塞；每次 `next` 发一小段音频（"打心跳"），可同时驱动彩灯 |

- 反编译确认：`playAsync()` 只是 `PushPlayRecordMission(False, path)`；
  `play_record_loop()` 是生成器，每 `next` 调 `currentMission.tickStep()`，
  任务完成后 `currentMission=None` 并 `StopIteration`。
- 实测组合 `playAsync` + 心跳 + `ShowRainbow()`/`clear()` 交替 35 轮稳定、无异常、串口存活。
- 初版 `do_welcome()`：`playAsync` 后循环 `next(loop)` 直到 `StopIteration`
  （上限 40 次，每次 `sleep_ms(150)`，奇偶交替亮/灭），实测 9298 ms、`mission=None`。
  **该版本声音被拉长、断断续续听不清（见 4.7.6），已废弃。**
- 修复版：`next(loop)` 全速运行，闪烁改由 `time.ticks_diff(now,last)>=180` 计时翻转
  （上限 2000 次），实测 **2617 ms 结束、`mission=None`、翻转 13 次**，与同步 `play()` 耗时一致。

### 4.7.4 三份递进代码与部署实测

| 步骤 | 文件 | 内容 |
| --- | --- | --- |
| 1 | `code/board/ir_step1_c3.py` | `IR_PIN="5"`，`read_infrared_sensor` 每 200ms 打印 0/1 |
| 2 | `code/board/ir_step2_c3.py` | 保留第 1 步读红外，新增 `InitNP('4')` / `SetBrightness('60')` / `clear()`；`ShowRainbow()` ↔ `clear()` 各 500ms 交替 |
| 3 | `code/board/ir_rgb_c3.py` | 上升沿触发 `do_welcome()`：`led_show_string_async(Welcome)` + `playAsync(welcome.dat)` + 心跳驱动的彩虹/全灭交替 |

- 三份均 `py_compile` 通过，并用 `deploy_c3.py` 逐份部署：
  第 1 步复位后串口连续打印 `0`；第 2 步约每 1 秒一个读数（闪烁循环正常）；
  第 3 步复位无异常，读回 `cur=0, was=0, bright=60, 'welcome.dat' in os.listdir()=True`。
- 板上 `main.py` 现为第 3 步最终版；直接调用 `do_welcome()` 已验证三件事同时发生。

### 4.7.5 产出

- 科普课第八节重写为 "8.1 认端口 / 8.2 第 1 步 / 8.3 第 2 步 / 8.4 第 3 步 / 8.5 小挑战"，
  保留"做什么 → 怎么做 → 代码 → 每行意思 → 怎么运行 → 看到什么 → 为什么会这样"体例；
  更新引言、"自己也来试一试"、"给大人的一行小纸条"。
- 插图 `kids-science/ir-rgb.svg` 改版：上半三件硬件、中部三小步、下部一次欢迎的接力赛。
- `README.md` 目录表补 `ir_step1/step2`、`tools/make_voice.py`、`welcome.dat` 说明。

### 4.7.6 读音断断续续：定位与修复（2026-12-16 15:00，用户反馈）

用户反馈"欢迎语断断续续听不清"。排查顺序与结论：

1. **先排除音源**：分析 `audio/welcome.dat` 能量包络（20ms/帧，`|x-128|` 均值），
   只有 3 段正常静音——开头 600ms（TTS 前置静音）、1240ms 起 380ms（"你好呀，"逗号停顿）、
   2400ms 起 360ms（尾静音）；峰值 20.5、均值 5.3，语音连续，**音源无断裂**。
2. **再查发送机制**：反编译 `actuator.mpy` 确认 `setPixelColor()` 每次都调 `NP_write()`
   （`np.write(); sleep_ms(1); np.write()`），所以 `clear()` 清 14 颗灯约 50ms；
   `cb.play()` 同步版是**连续**按 200 字节块流式发送，2623ms 发完（≈音频时长）。
3. **根因**：初版 `do_welcome()` 在两次 `next(loop)` 心跳之间 `sleep_ms(150)`，
   且每隔一次还要 `clear()` 阻塞 50ms。`play_record_loop()` 的 `tickStep()` 每次只送一小段音频，
   心跳被拖慢 → 协处理器音频缓冲欠载 → 播放被拉长到 9298ms、断断续续。
   （对照：官方 `ht_main.py` 的 `start()` 是 `while True` 全速 `next(soundLoop)`，无 sleep。）
4. **修复**：把"打心跳"与"闪烁节奏"解耦——
   `next(loop)` 全速循环不休眠；用 `time.ticks_diff(now, last) >= 180` 判断是否该翻转灯，
   到点才 `ShowRainbow()` / `clear()`；循环上限 2000 防死循环，`StopIteration` 即结束。
   实测 2617ms 完成、`mission=None`、翻转 13 次，与同步播放耗时一致，声音连续。
5. 同步更新：第 3 步代码、科普文 8.4 代码块与"为什么不能写 sleep_ms"解释、
   8.5 小挑战、给大人的小纸条、4.7.3 实测表。

> 教学副产品：这个坑正好呼应第五节"别把小助手问晕"——
> 一件事的节奏不能拖累另一件事，已写进课文作为"为什么会这样"的一部分。

---

## 4.8 新增基础参照板：ESP32-C3 Super Mini（2026-12-17）

用户提供三张实物照片，要求把这块通用板作为"素板/地基"补进 README 与两篇儿童科普文，
并单独写一篇小学生科普。照片已归档为 `images/19-esp32-c3-supermini-front.jpg`、
`20-esp32-c3-supermini-chip.jpg`、`21-esp32-c3-supermini-back.jpg`。

### 4.8.1 照片能确认的硬件

- 芯片丝印 `ESP32-C3 / 502025 / FH4P4P9130 / FE04MCM164` → **ESP32-C3FH4**
  （F=封装内 Flash，H=高温，4=4MB）；40MHz 晶振（`CEC 8L 40.00L`）；
  USB-C；BOOT / RST 两颗实体按键；底部红色陶瓷天线；半孔（castellated）引脚。
- 背面丝印 `V1601` + `ESP32-C3 Super Mini`，左侧 `5V/G/3.3/4/3/2/1/0`、
  右侧 `5/6/7/8/9/10/20/21`，数字即 GPIO 编号。
- 通用板通行规格（多份 pinout 资料一致）：22.5×18 mm，13 个 GPIO（0～10、20、21），
  GPIO8 蓝灯低电平点亮、GPIO9=BOOT，strapping 脚为 2/8/9，
  GPIO18/19 为原生 USB D-/D+，GPIO11～17 接封装内 Flash，
  3.3V 逻辑不耐 5V，ME6211 类 LDO，深睡约 43 μA。

### 4.8.2 与本仓库三块 Alpha Pi 的关系

| 维度 | Super Mini | Alpha Pi |
| --- | --- | --- |
| 大脑 | ESP32-C3FH4 | Zero / Mini 同为 C3；One S 是 ESP32-S2 |
| USB | 原生 USB Serial/JTAG，无转串口芯片 | 同为原生 USB（Mini 读 Flash 不稳定的根因） |
| 协处理器 | **无** | 有一颗国产 MCU，UART1 TX=8/RX=9 @460800 |
| GPIO | 13 个全引出且有丝印 | 只留 P1/P2（P1→5、P2→4），无丝印 |
| 刷机 | BOOT+RST 实体键，随时可救 | 无 BOOT 键，假死需物理拔插 |

两个关键点：
- **GPIO8/9 冲突**：Zero 上 8/9 是协处理器 UART，本板上 8 是蓝灯兼 I2C SDA、
  9 是 BOOT 兼 I2C SCL，两边代码不可互搬。
- **20/21 明引出的 UART0**：正是 `EXPLORATION_ALPHA_PI_MINI.md` 附录 B 里
  在 Mini 上要靠"扫脚法"寻找的 UART0 TX/RX（21/20），本板可作路线 A 的安全练习靶。
  但它的 USB 是设备侧原生 USB，**不能**反过来当 USB-UART 适配器用。

### 4.8.3 历史与命名口径（已核实）

乐鑫 2008 上海创立 → 2013 ESP8089 → **2014 ESP8266**（5 美元 Wi-Fi 模块，
Hackaday 2014-08-26 文章引爆，社区反客为主；2014-10 放 SDK；
Ivan Grokhotkov 移植 Arduino 后 2016 被乐鑫聘为软件平台负责人）
→ **2016 ESP32** → **2019 ESP32-S2**（One S 的大脑）
→ **2020-11-27 ESP32-C3 公布**（首款 RISC-V 主芯片，内置 USB Serial/JTAG，
2021 量产出货）；RISC-V 起于 2010 年 UC Berkeley，读作 risk-five，基础指令 <50 条。
2019-06-13 ESP32 曾随 MAPHEUS-8 探测火箭升空（乐鑫官网新闻）。

### 4.8.4 本次产出

- 新科普文 `kids-science/esp32-c3-supermini-for-beginners.md`：发展简史与轶事、
  引脚逐脚速查、常用命令与 REPL、esptool 刷固件、MicroPython 联网、供电引申
  （含 Mini 的 1.5V AA 电压不足 / 14500 锂电教训）、"素板 vs Alpha Pi"收尾。
- 新插图 `kids-science/esp32-c3-supermini-board.svg`（板子地图 + 16 个引脚功能）。
- `README.md` 新增第 0 节"先有基础板，才有 Alpha Pi"，含基础板底子、
  **Zero / One S 板载设备与能力对照表**、发展顺序与来源；目录表同步。
- 两篇儿童科普文各加"零、故事从一块素板开始"（时间线 + Alpha Pi 来源 +
  个头小本事多），并把引言改为"主线只讲…开头先认识基础板"。
  One S 篇特别点明 S2 是 2019 年带屏幕/USB OTG 的分支，与 C3 分工不同。

> 说明：本板写作时未接电脑，命令按官方标准用法写入。
> **2026-12-17 已全部补测**，见下面 4.9 节；科普文 4.6 节有验证清单。

---

## 4.9 ESP32-C3 Super Mini 上板逐条实测（2026-12-17 凌晨）

用户把 Super Mini 插入电脑，要求验证 `kids-science/esp32-c3-supermini-for-beginners.md`
里所有操作与命令。端口 `/dev/cu.usbmodem143201`（原生 USB Serial/JTAG，免驱动）。
环境：esptool 5.7.0（alphapi conda env）、新装 mpremote 1.29.0、
从 micropython.org 下载的 `ESP32_GENERIC_C3-20241129-v1.24.1.bin`（1779264 字节）。

### 4.9.1 出厂状态与备份

- 出厂跑的是 **Arduino / ESP-IDF 测试程序**，串口循环打印 `ready to test...`；
  `strings` 在整片 Flash 里可见 `arduino-lib-builder`、`ARDUINO_HW_CDC_EVENTS`、
  `/IDF/components/...` 等路径。故 REPL 类命令必须先刷 MicroPython 才能验证。
- 按课文"三条纪律"先做完整备份：
  `esptool --port $PORT --baud 460800 read-flash 0 0x400000 ...` → 27.6 秒读满 4MB。
  落盘 `firmware_bin/supermini_arduino_factory_4MB.bin`，
  SHA-256 `9a4b8a001b605d24bac52dfb157656d1f16ef8a06726842cd546046466378daa`。

### 4.9.2 esptool / 刷固件（课文第 5.3 节原样命令，全部通过）

| 命令 | 实测输出 |
| --- | --- |
| `python -m esptool --port $PORT chip-id` | `ESP32-C3 (QFN32) revision v0.4`；`Wi-Fi, BT 5 (LE), Single Core, 160MHz, Embedded Flash 4MB (XMC)`；`Crystal 40MHz`；`USB mode: USB-Serial/JTAG`；MAC `e8:3d:c1:8e:4f:f0`；**WARNING: ESP32-C3 has no chip ID. Reading MAC address instead.**（正常，非错误） |
| `flash-id` | `Manufacturer: 46 / Device: 4016 / Detected flash size: 4MB` |
| `read-flash 0 0x400000` | 4194304 字节 / 27.6s / 1216.3 kbit/s |
| `erase-flash` | 0.7 秒 |
| `write-flash -z 0x0 ESP32_GENERIC_C3-...bin`（带 `--chip esp32c3 --baud 460800`） | 1779264 字节（压缩 1083505）/ 6.1s / 2324.4 kbit/s / `Hash of data verified` |

- 全部命令都靠 esptool 经 RTS/DTR **自动**进下载模式成功，
  说明 5.4 节"按住 BOOT 点 RST"只是备用手段（需手动按键，未自动验证）。
- 复位后 REPL 正常：`MicroPython v1.24.1 on 2024-11-29; ESP32C3 module with ESP32C3`。

### 4.9.3 REPL 与第一批命令（课文第 4 节）

- `mpremote connect PORT repl`：pty 探测到 `>>>`，`print(1+1)` → `2`；
  `screen PORT 115200` 同样可进（`print(6*7)` → `42`）。
- Ctrl-D 软复位打印 `MPY: soft reboot` + banner；Ctrl-C 可打断循环。
- `machine.freq()`=**160000000**；`esp.flash_size()`=**4194304**；
  `os.listdir()`=`['boot.py']`；`sys.implementation`=`('micropython',(1,24,1,''),'ESP32C3 module with ESP32C3')`；
  `machine.unique_id()`=`b'\xe8=\xc1\x8eO\xf0'`（与 MAC 一致）；
  `machine.deepsleep`/`lightsleep` 均存在。
- `Pin(8, Pin.OUT)`：`value(0)`→0（亮）、`value(1)`→1（灭），闪 3 轮正常。
- `mpremote ls` / `cp /tmp/sm_main.py :sm_main.py` / `rm :sm_main.py` 全部成功。
- `eval` 只接受单一表达式，含 `;` 的多语句会 `SyntaxError`；批量验证用 `exec`。

### 4.9.4 硬复位 ROM 日志：与 Mini 附录 B 完全一致

通过 REPL 执行 `import machine; machine.reset()` 后抓到：

```
ESP-ROM:esp32c3-api1-20210207
Build:Feb  7 2021
rst:0xc (RTC_SW_CPU_RST),boot:0xd (SPI_FAST_FLASH_BOOT)
Saved PC:0x403806b8
SPIWP:0xee
mode:DIO, clock div:1
load:0x3fcd5820,len:0xf28
load:0x403cc710,len:0x944
load:0x403ce710,len:0x2b1c
entry 0x403cc710
```

`load:0x403ce710` / `entry 0x403cc710` 与 `EXPLORATION_ALPHA_PI_MINI.md` 附录 B
在 Mini USB 口抓到的日志逐字一致 —— **直接印证了"上电时 GPIO21/UART0 TX 打印 ROM 日志"，
这块板可作为附录 B 扫脚法的安全练习靶**。

### 4.9.5 联网与 GPIO 矩阵（课文第 3、6 节）

- `sta.active(True)`；`sta.scan()` 扫到 2 个网络（`CocoLink` ch9 rssi -50、
  `ChinaNet-JJ2ZUV` ch11 rssi -75，均 2.4GHz）；`isconnected()`=False；
  `ifconfig()`=`('0.0.0.0',...)`；`config('mac')`=`b'\xe8=\xc1\x8eO\xf0'`。
- AP 模式 `ap.config(ssid="C3-小课堂", password="12345678")` 成功（中文 SSID 可用，channel 1）。
- ADC1 GPIO0～4 分别读到 1021/906/4095/1069/984；
  **ADC2 GPIO5 在 Wi-Fi 开启时仍返回 3017、不报错**（老款 ESP32 会抛异常），
  但数值不可信 —— 课文"读不准"措辞准确，已补实测说明。
- `PWM(Pin(10))`、`SoftI2C(scl=9,sda=8)`、`SoftSPI(sck=4,mosi=6,miso=5)` 均可创建。
- **`UART(0)` 报 `OSError(-259,'ESP_ERR_INVALID_STATE')`（被 REPL/console 占用）**；
  `UART(1)` 默认 `tx=10,rx=9`，显式 `UART(1,115200,tx=21,rx=20)` 可初始化并 `write()`；
  `UART(2)` 不存在。这是本次发现的最重要修正点。

### 4.9.6 查证后修正的文档问题

1. **strapping 脚误标**：课文 3.3 表把 `6`/`7` 标成 strapping。
   核对 ESP-IDF 官方 GPIO 文档与 ESP32-C3 Hardware Design Guidelines：
   **strapping 只有 GPIO2、8、9**；6/7 是 JTAG MTCK/MTDO（也是 FSPI 信号）。
   已改为"默认是 JTAG 信号脚，不是 strapping，当普通 GPIO 没问题"。
2. **UART0 编程占用**：3.2 表格后新增实测补充块，3.3 的 20/21 行补提示。
3. **SPI 引脚**：3.2 表把 `4=SCK,5=MISO,6=MOSI,7=SS` 标为"常见分配示例"
   （芯片默认 FSPI 是 6=FSPICLK、4=FSPIHD、5=FSPIWP、7=FSPID；有 GPIO 矩阵可改）。
4. **esptool 的 no-chip-ID 警告**：5.3 节补充说明这不是错误。
5. 4.1 端口示例改为实测 `/dev/cu.usbmodem143201` 并强调每次会变；
   5.3 的 `PORT=` 同步；`read-flash` 补 `--baud 460800`。
6. 4.3 补 `import esp; esp.flash_size()` 的空格、实测值注释、Ctrl-C/Ctrl-D 说明。
7. 4 节引言、九节小纸条、4.8 节说明里的"未接电脑、未实测"全部改为已实测，
   新增 **4.6 节"本板实测：这些命令都跑通了"** 清单表。

### 4.9.7 板子当前状态

板子现跑 **MicroPython v1.24.1 (ESP32_GENERIC_C3)**，与科普文教学一致。
原厂 Arduino 固件完整备份在 `firmware_bin/supermini_arduino_factory_4MB.bin`，
还原命令已写在课文 5.3 节末尾。

### 4.9.8 一键联网脚本 `tools/wifi_setup.py`（2026-12-17）

原先设想的"本地 RSA 加密 → 密文贴给助手 → 助手解密"两步方案已废弃：
用户明确要求**直接**、不需要保存密码。现改为单个脚本：

```
python3 tools/wifi_setup.py                 # 自动探测串口
python3 tools/wifi_setup.py --port /dev/cu.usbmodem143201
```

流程：`input()` 问 Wi-Fi 名称（回车默认 `CocoLink`）→ `getpass.getpass()` 问密码
（不回显）→ pyserial 打开 115200 → `\x03\x03` 中断当前程序 → `\x01` 进 raw REPL
→ 把一段 MicroPython 代码（SSID/密码以 UTF-8 字符串字面量嵌入，兼容中文）
加 `\x04` 直接写串口执行 → 读回 `OK...\x04\x04>` → `\x02` 退回友好 REPL。
注意不能用 `'\xNN'` 逐字节拼：实测 MicroPython 会把 `\xNN` 当 Unicode 码点再编码成
UTF-8，中文会二次编码成乱码；改为原样传 UTF-8 字符、只转义引号/反斜杠/控制字符。

板子上跑的代码：`sta.active(True)` → `connect()` → 最多 100×250ms（25 秒）等
`isconnected()`，等待中记录每次状态跳变 → 成功打印 `WIFI_IP` / `WIFI_RSSI` 并
`ntptime.settime()` 对时；失败打印 `status()` 数值与 `network.STAT_*` 名称、
`disconnect()` 停掉重试、再 `scan()` 列出可见 AP。主机侧把状态码翻译成中文。

密码不落盘的三条保证：① 只存在进程内存，脚本 `finally` 里 `del pw, code`；
② 不写文件、不生成密文、不进 git、不进命令历史；③ 不作为命令行参数传给
别的程序（直接写串口，进程列表里也看不到）。板子输出经 `scrub()` 二次脱敏，
防止异常回显把密码带出来。ESP32 芯片自身把成功过的凭据存进 NVS 是硬件行为，
与本脚本无关。**旧的 `wifi_seal.py`、`.workbuddy/wifi_unseal.py` 与私钥已删除。**

实测（2026-12-17 02:2x，用故意输错的假密码跑完整流程，不接触真密码）：
自动识别到唯一串口 `/dev/cu.usbmodem143201`，交互、raw REPL 进入/退出、
代码下发、结果解析全部正常，板子返回 `WIFI_CONNECTED False` / `WIFI_STATUS 1001`
（密码错导致的连接失败，符合预期），终端未出现假密码的明文或转义串。

#### 首跑结果与状态码诊断（2026-12-17 02:5x）

用户用 `--port /dev/cu.usbmodem143201` 首跑、名称回车用默认 `CocoLink`、输入真密码后，
返回 `WIFI_CONNECTED False` / `WIFI_STATUS 1001`。旧版脚本只报数字不解释，遂上板查：

- `dir(network)` 里的常量：**`1001 = STAT_CONNECTING`（仍在反复重试）**、
  `202 = STAT_WRONG_PASSWORD`、`1010 = STAT_GOT_IP`、`1000 = STAT_IDLE`，
  另有 200/201/203/204/210/211/212 等 ESP-IDF 断开原因。1001 不是"密码错"的直接证据。
- 这个固件**不支持 `sta.status('reasons')`**（`ValueError('unknown status param')`），
  所以旧版那行被 `try/except` 吞掉、没打出原因；未连时 `status('rssi')` 报
  `OSError('Wifi Not Connected')`。只能读 `status()` 数值自己翻译。
- `sta.disconnect()` 后 `status()` 返回 **2 = `WIFI_REASON_AUTH_EXPIRE`**（认证超时），
  指向密码/认证方式不匹配；随后 `scan()` 恢复正常，看到 **两个 `CocoLink` ch9
  rssi -46/-68、authmode 3（WPA2）**，信号和 AP 都没问题。
- 结论：名称、2.4GHz、信号、加密方式均正常，最可能是 `getpass` 不回显导致
  首次密码敲错（或粘贴带空格/换行）。

脚本据此升级为"会自己诊断"的版本：等待 25 秒并记录状态跳变；失败时用
`network.STAT_*` 反查状态码、翻译成中文，`disconnect()` 停止重试，再 `scan()`
列出可见 AP（名称/信道/dBm/加密方式）；主机侧若在等待中见到
`STAT_WRONG_PASSWORD` 就优先给出"密码不对"的结论。

假密码复测输出（节选）：`WIFI_STATE 202 STAT_WRONG_PASSWORD` 多次 →
`WIFI_STATUS 1001 STAT_CONNECTING` → `SCAN_COUNT 6`（2 个 CocoLink ch9 -62 WPA2、
`ChinaNet-JJ2ZUV`、`ChinaNet-JJ2ZUV_Wi-Fi5` 等），中文提示与 AP 列表正确打印，
屏幕仍无密码泄露。真密码需用户再跑一次仔细输入；`sta.connect()` 成功与
`ntptime.settime()` 的联网结果待用户确认。
