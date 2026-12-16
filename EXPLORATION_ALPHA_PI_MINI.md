# Alpha Pi Mini 探索记录

日期：2026-12-16  
状态：**身份已确认；核心玩法已根据实物结构确认；GPIO 与 API 待板载 REPL 恢复后实测。**

这块板是用户新提供的第三块 Alpha Pi 板：**Alpha Pi Mini**。它和 Zero、One S 都不同：
它不是"小灯板"或"彩屏板"，而是一辆带两个减速电机和轮胎的**循迹小车底盘**。

---

## 1. 已证实：板子身份与大脑

### 1.1 USB 身份

macOS 识别到：

```text
/dev/cu.usbmodemAlphaPi_MINI2
USB Vendor Name: HETAO
USB Product Name: AlphaPi_MINI
USB Serial Number: AlphaPi_MINI
idVendor  = 12110 (0x2F4E)
idProduct = 263   (0x0107)
```

查询命令：

```bash
ioreg -p IOUSB -l -w0 | grep -i -B 5 -A 12 -E 'AlphaPi|MINI|ESP32'
ls -l /dev/cu.usbmodem*
```

### 1.2 芯片与 Flash

用项目专用 conda 环境里的 esptool 5.7.0 读取到一次完整身份信息：

```text
Chip type:          ESP32-C3 (QFN32) (revision v0.4)
Features:           Wi-Fi, BT 5 (LE), Single Core, 160MHz,
                    Embedded Flash 4MB (XMC)
Crystal frequency:  40MHz
MAC:                34:cd:b0:43:dd:f0
```

对应命令（只读）：

```bash
conda activate alphapi
python -m esptool --port /dev/cu.usbmodemAlphaPi_MINI2 chip-id
```

> 注意：后来再次尝试 `read-flash` 时，板子返回 `No serial data received`。
> 这和之前 Zero / One S 协处理器假死类似：当前应用可能占用了 USB CDC，
> 或者芯片尚未进入下载模式。此时不要反复刷机，先尝试物理断电/重新插拔。

### 1.3 板面丝印与结构（来自用户照片）

照片：`images/09-alphapi-mini-top.jpg`、`images/10-alphapi-mini-bottom.jpg`。

从照片可以直接读到：

- 主板丝印：`HT-CT_AlphaPi_Mini_V1.0.010.240704`。
- 大脑位置标有 `ESP32-C3`。
- 左右各一个**黄色减速箱 + 黑色轮胎**，构成两轮差速小车。
- 板前方伸出两个黑色探头，板面印有"循迹传感器"，用于检测地面黑线。
- 有 **A / B 两个轻触按键**。
- 有 **USB 接口** 和 **电源开关**。
- 电池盒丝印为 **1×1.5V AA（1 节）**；用户实测实际装的是**一节 14500 锂电池**（外形同 AA，标称 3.7V，可充电）。见第 10 节。
- 板边有多组 LEGO 兼容孔位，可以拼装传感器支架、结构件。
- 丝印有"左前 / 右前 / 左后 / 右后"等方向提示（供组装与接线参考）。
- 板上有蜂鸣器/声音器件、LED 指示与若干接口座（具体型号待确认）。

补充照片：`images/11-alphapi-mini-bottom-v1.0.010.jpg`、`images/12-alphapi-mini-bottom-closeup.jpg`、
`images/13-alphapi-mini-bottom-wide.jpg`。这组照片把底面结构拍得更清楚：

- 完整版本号确认是 `HT-CT_AlphaPi_Mini_V1.0.010.240704`（比之前读到的更长）。
- 两路循迹探头分别编号为 **①** 和 **②**，丝印"循迹传感器"用箭头分别指向它们。
- 两路探头旁各有 **STATUS1 / STATUS2** 状态指示灯与调节元件。
- 板边有 **4 颗橙色 LED** 指示条，丝印附近写有"氛围灯1 / 氛围灯2"。
- 电池盒丝印 **1×1.5V AA（1 节）**，带弹簧与极性标识；另有电池接线座。用户实测用的是一节 14500 锂电（3.7V）。
- A/B 两个轻触按键在另一面（最初照片已拍到），白色三角件是 LEGO 兼容结构件，不是按键。
- 板中部有一个金属圆柱状器件，用途未确认（可能是按钮或传感器），不要随意短接。

---

## 2. 较可信推测：它怎么动起来

> 以下不是官方 API 声明，而是根据实物结构与 ESP32-C3 常规用法推断。

### 2.1 两轮差速

Mini 有两个独立电机，分别驱动左右轮：

| 左右轮速度 | 小车动作 |
|---|---|
| 左 = 右，向前 | 直行 |
| 左 = 右，向后 | 后退 |
| 左慢 / 右快 | 向左转 |
| 左快 / 右慢 | 向右转 |
| 左 = -右 | 原地旋转 |

这就是"差速底盘"：不需要方向盘，靠两边轮子速度不同来转弯。

### 2.2 循迹传感器

板前两个探头向下/向前探测地面。常见反射式红外传感器逻辑是：

- 照到白线/白纸：反射强，输出一种电平；
- 照到黑线：反射弱，输出相反电平。

两个探头就像小车的两只"眼睛"：

| 左眼 | 右眼 | 常见处理方式 |
|---|---|---|
| 白 | 白 | 直行 |
| 黑 | 白 | 向左修正 |
| 白 | 黑 | 向右修正 |
| 黑 | 黑 | 停车/寻找黑线 |

**注意**：黑线对应高电平还是低电平因模块而异，必须现场读数确认，不能直接写死。

### 2.3 MicroPython 与厂方封装

Zero 已知使用 MicroPython，并有 `actuator`、`controlBoard`、`sensor`、`basic` 等厂方模块。
Mini 同为 HETAO / ESP32-C3，因此**可能**也跑 MicroPython 并有类似工具箱。

但公开资料与本地备份都没有 Mini 的官方手册/API，不能直接假设：

- `sensor.read_infrared_sensor()` 是否存在；
- 电机函数名是否是 `set_motor()`；
- A/B 按键 GPIO 是否与 Zero 相同；
- 蜂鸣器声音文件是否兼容 Zero。

这些列为"待实测"。

---

## 3. 未知待实测

1. Mini 当前固件是否能进入 MicroPython REPL；USB CDC 被应用占用时需要物理断电/拔插或进入下载模式。
2. 完整 4MB Flash 备份尚未成功生成；`read-flash` 需在板子可靠进入下载模式后重做。
3. 电池数量与供电电压（照片显示两节 AA 电池仓，但正接/反接与稳压电路待查）。
4. 电机驱动芯片型号、GPIO 编号、PWM 频率、转向极性。
5. 循迹探头数量、输出电平、采样阈值。
6. A/B 按键的 GPIO 与按下电平。
7. 蜂鸣器/喇叭的驱动方式，以及是否有可播放的私有音频格式。
8. 厂方封装模块名与 API。

---

## 4. 安全探测流程（建议顺序）

### 4.1 先确认身份，不动固件

```bash
conda activate alphapi
python -m esptool --port /dev/cu.usbmodemAlphaPi_MINI2 chip-id
```

如果命令能连上，再尝试**只读完整备份**：

```bash
python -m esptool --port /dev/cu.usbmodemAlphaPi_MINI2 --baud 115200 \
  read-flash 0 0x400000 alphapi_mini_full_4MB.bin
```

> 在任何写 `main.py`、上传模块或刷机之前，必须先确认备份文件存在且大小是 4194304 字节。

### 4.2 尝试看 REPL 输出

```bash
python -m serial.tools.miniterm /dev/cu.usbmodemAlphaPi_MINI2 115200
```

如果没有任何输出，不要连续敲击/反复刷机；先物理拔插 USB，必要时断电再上电。

### 4.3 若 REPL 可用，只做只读查询

`code/host/probe_mini_safe.py` 提供了一组只读取信息的探针：

- `sys.version`、`machine.freq()`；
- `os.listdir('/')`；
- 常见模块 `sensor`、`controlBoard`、`actuator`、`basic` 是否存在；
- 列出模块里以 `read`、`motor`、`key`、`button` 等开头的名字。

它**不会**写文件、不会刷机、不会启动电机。

### 4.4 电机安全测试原则

在 GPIO 未确认前，不要让轮子直接落地：

1. 把小车架空， or 用支架撑住车身；
2. 只让电机转 0.2 秒；
3. 先确认左右轮实际转向，再决定代码里的正负号；
4. 发现异常立刻断电。

---

## 5. 玩法清单

按从易到难排列：

1. **认零件**：找出大脑、电池、开关、A/B 键、电机、循迹探头。
2. **按 A/B 发声/闪灯**：先确认按键输入与输出器件。
3. **原地转圈**：左右轮反相短转，验证差速原理。
4. **直行与转弯**：左右轮同向不同速。
5. **巡线**：两只"眼睛"看黑线，按偏差修正方向。
6. **避障**：加装超声波/碰撞传感器，遇到障碍转向。
7. **遥控**：用手机或电脑通过 BLE / Wi-Fi 发指令。
8. **循线比赛**：用胶带在桌面画赛道，比谁跑得稳。
9. **图形化编程**：若厂方提供图形化工具，可把积木块生成的代码上传。
10. **加装 LEGO 结构**：用板边孔位扩展传感器、挡板或装饰。

---

## 6. 参考资料与可信度

- 本地实测：USB 枚举、esptool 芯片信息、用户照片。
- 本地项目：`README.md`、`EXPLORATION_2026.md` 中对 Zero / One S 的记录（仅供生态背景，不能当成 Mini 的 API）。
- 公开搜索：没有找到 HT-CT_AlphaPi_Mini 的官方手册/API/固件。
- 通用参考：
  - <https://github.com/eggfly/AlphaPi>（AlphaPi 生态背景，非 Mini 手册）
  - <https://gitee.com/iuact/AlphaPi>（AlphaPi 生态背景，非 Mini 手册）
  - <https://kevsrobots.com/learn/micropython_robotics/04_line_following.html>（MicroPython 巡线通用原理）
  - <https://github.com/Anda2012/Open-line-tracer>（通用巡线器参考）

---

## 7. 结论

Mini 是一辆以 **ESP32-C3** 为大脑、带 **两路减速电机**和**红外循迹传感器**的差速小车。
它最适合用来学习"输入 → 判断 → 输出"：循迹探头是输入，程序做判断，电机是输出。

目前最稳妥的下一步是：让板子恢复 REPL → 完成 4MB 只读备份 → 实测 GPIO 与模块 API → 再写能直接上板运行的巡线程序。
在此之前，所有示例代码都应明确标注"引脚号待替换"，不能当作已经验证的官方例程。

---

## 8. 第二轮无人值守深挖（2026-12-16 03:25 后）

### 8.1 串口/下载模式卡点的精确定位

继续探测后，情况比"波特率不对"更明确：

1. 用 pyserial 在 **460800、115200、921600、74880** 四个波特率下分别读取，
   并配合三组 DTR/RTS 复位序列（空闲、经典切换、RTS 脉冲），**全部没有任何输出**。
2. 用 esptool 的 `--trace` 观察，能看到它持续写出 SYNC 包：

```text
Cmd SYNC (0x08) | data_len 36 | ...
Write 46 bytes: c0 00 08 24 ... 55 55 ... c0
No serial data received.
```

这说明：SYNC 包确实写到了串口，但芯片没有回包，也就是 **Mini 当前没有进入 ROM 下载模式**。
`--before default-reset`、`--before usb-reset`、`--before no-reset` 都试过，结果一致。

**结论**：需要一次真正的物理干预——断电拔插 USB，或按住板上的 A/B 键再上电，使芯片进入下载模式。
在此之前的"无响应"不要再归因于波特率。

### 8.2 公开资料的新证据（只作为生态背景，不是 Mini 官方手册）

这轮检索没有找到 `HT-CT_AlphaPi_Mini` 的专用手册、固件包或课程页。但找到了 AlphaPi 主线板的公开拆解资料，值得作为背景：

- 公开仓库：<https://github.com/eggfly/AlphaPi>
- 公开镜像：<https://github.com/yuyixg/AlphaPi>
- CSDN 拆解：<https://blog.csdn.net/weixin_29164497/article/details/158817515>
- 爱代码拆解：<https://icode.best/i/85564752406381>

与 Zero 主线板相关的公开事实：

- 主控为 ESP32-C3，MicroPython 1.19.1；
- REPL 常用 **460800** 波特率（这解释了为什么 115200 试探没有输出）；
- 公开 GPIO 映射：A=GPIO10、B=GPIO20、C=GPIO21；SC7A20 加速度计 SDA=6、SCL=7；板载协处理器 UART TX=8、RX=9，波特率 460800；
- 核心库为 `control_board_v1.mpy`，提供 `led_show_bytes()` / `led_show_bytes_async()` 和 `PlayRecordMission`；
- 官方提醒：硬件版本和固件随时更新，必须先备份自己板上的 Flash。

> 这些 GPIO **不能**直接套到 Mini 上。Mini 的 A/B 键、电机、循迹探头走线可能完全不同。
> 它们的价值是告诉我们：Mini 大概率也跑 MicroPython，且 460800 是需要优先尝试的串口速率。

核桃编程官方发布稿也确认 AlphaPi 平台支持通过扩展硬件控制电机和多种传感器，
并提到"自动驾驶、人脸识别、智能穿戴"等作品方向：
<https://m.cnhubei.com/content/2023-12/19/content_17131463.html>

### 8.3 循迹传感器的通用电平规律

通用 TCRT5000 反射式循迹模块资料显示：

- 工作电压常见 3.3V–5V；
- 检测高度约 0–3cm，安装过高会导致检测不到；
- 很多模块"黑线输出高电平、白线输出低电平"，但也有模块相反，必须实测；
- 模块上通常有电位器调阈值和指示灯辅助校准。

参考：

- <https://www.kevsrobots.com/learn/micropython_robotics/04_line_following.html>
- <https://www.keyesrobot.cn/projects/KE3051/zh-cn/latest/docs/4.Arduino教程/4.3 课程/第05课.html>
- <https://arduwiki.com/html/index.php?oldid=2457>

这验证了模板里 `BLACK_IS_HIGH` 这个开关是必要的，不能写死。

### 8.4 目前可交付与不可交付的边界

**可以交付**：

- 板子身份与结构确认；
- 科普文、结构图、循迹原理图；
- 只读探针脚本与带安全锁的巡线模板；
- 明确的恢复连接步骤和实测清单。

**暂时不能交付**：

- 已实测的 GPIO 映射；
- 可直接上板运行的巡线程序；
- 完整的 4MB Flash 备份；
- 电机/传感器/按键的真实响应曲线。

原因不是资料不足，而是物理状态阻塞：需要有人把板子断电重插，或按住按键进入下载模式。
完成后，按第 4 节流程继续即可闭环。

### 8.5 专家技能检索结果

为避免"凭经验猜"，另外检索了 ESP32 相关专家与可安装技能。找到的技能候选（**未安装**，需要用户确认）：

- **ESP32开发助手**（`esp32-dev-assistant`）：覆盖 ESP32-C3、MicroPython、外设接线与 GitHub 参考项目裁剪。
- **AI 直连 ESP32 开发板**（`esp32-devkit`）：让 AI 直接找板、写固件、烧录、看串口输出并迭代。
- **Embedded IoT Toolkit**（`embedded-iot-toolkit`）：Arduino/ESP32 代码生成与引脚规划。
- **ESP32-S3-N16R8 固件开发**（`esp32s3-n16r8-dev`）：偏 S3/ESP-IDF，Mini 是 C3，参考价值有限。
- **逆向工程项目检索与分析**（`awesome-re-navigator`）：适合固件/协议逆向检索。

专家候选卡已在会话中展示，但无人值守期间没有选择，因此没有启用任何专家。

---

## 9. 第三轮：供电问题的定位（2026-12-16 09:40 后）

这一轮出现了一个决定性的新事实，需要单独记录，因为它改变了卡点的归因。

### 9.1 现象

1. 按用户指引"按住 B 键插 USB 再松手"后，esptool 报：

```text
ERROR: Could not open /dev/cu.usbmodemAlphaPi_MINI2,
the port is busy or doesn't exist. [Errno 2] No such file or directory
```

2. 连续检查 `/dev/cu.*` 与 `ioreg -p IOUSB`、`system_profiler SPUSBDataType`：
   **VID 12110 (0x2F4E) / AlphaPi_MINI 设备在整个 USB 树上完全消失**，
   不是"端口忙"，而是"设备根本没枚举"。

3. 用户明确说明：**"没按 A/B，没有电池，已经重新插拔 USB 线"**。
   即电池仓里没有装 AA 电池，小车完全依赖 USB 供电。

### 9.2 归因更新

早前的结论是"芯片没进 ROM 下载模式"（第 8.1 节）。这一轮要修正为：

> **在缺少电池供电的情况下，这块板的 USB 设备枚举本身就不成立。**
> 根因优先怀疑**系统供电**，而不是波特率、DTR/RTS 时序或下载模式。

理由：

- 如果芯片只是没进下载模式、仍在跑应用，USB 设备（CDC/串口节点）应当仍然枚举；
- 现在设备在 USB 树里完全不存在，意味着芯片/USB 外设没有正常上电启动；
- 这类带电机的底盘板常把电池作为主电源，USB 仅用于数据/烧录，
  没电池时可能达不到启动条件（尤其电机驱动与 USB 共电源域时）。

### 9.3 下一步（需要用户配合的一次性动作）

装上电池（用户实际用的是一节 14500 锂电）后重新插入 USB。预期：

- USB 树重新出现 `AlphaPi_MINI`（VID 12110 / PID 263）；
- 再按第 4 节流程做只读备份 → 460800 REPL → `probe_mini_safe.py` → GPIO 实测。

在供电恢复以前，不再重复按键复位、不再尝试刷机，也不把任何模板代码当作"已上板验证"。

### 9.4 科普文的同步修订

- 修正了底面近照的相对路径（`../images/11-...jpg`）；
- 在"第 1 课"强调**装电池是所有玩法的前提**：没有电池时电脑连串口都看不到，
  自然谈不上上传程序或让轮子转动。

---

## 10. 第四轮：装电池后恢复枚举，但 Flash 读取卡在数据流（2026-12-16 09:58 后）

### 10.1 供电假设完全证实

用户装上一节 **14500 锂电池**后，板上的灯亮了。立即复查：

```text
/dev/cu.usbmodemAlphaPi_MINI2        <- 串口节点重新出现
AlphaPi_MINI@14320000                 <- USB 设备重新枚举
idVendor 12110 / idProduct 263        <- 与之前完全一致
UsbPowerSinkAllocation = 500          <- 500mA
```

**结论**：第 9 节的供电归因正确。Mini 必须由电池供电才会枚举 USB；
没有电池时，USB 设备在操作系统里完全不存在。这个坑已闭环。

> 电池规格更正：电池盒丝印是 `1×1.5V AA`（**1 节**），但用户实际用的是
> **一节 14500 锂电**（外形同 AA，标称 3.7V，充满约 4.2V，可充电）。
> 之前文档写的"2 节 AA"是从电池仓外形推断，现据用户实测更正。
> 14500 电压高于普通 AA，可能为后面的串口噪声埋下伏笔（未证实）。

### 10.2 恢复后第一次连接：芯片身份读到了

装电池后第一条 esptool 命令成功（先连接、后读，未中途复位）：

```text
Chip type:  ESP32-C3 (QFN32) (revision v0.4)
Features:   Wi-Fi, BT 5 (LE), Single Core, 160MHz, Embedded Flash 4MB (XMC)
Crystal:    40MHz
MAC:        34:cd:b0:43:dd:f0
Uploading stub flasher... Running stub flasher... Staying in bootloader.
ERROR: Serial data stream stopped: Possible serial noise or corruption.
```

也就是说：**连接、识别、上传 stub 都成功，卡在真正传输 Flash 数据的阶段**。

### 10.3 卡点的新定位：不是连接，是数据流

- 11 次以上的分块/参数测试（57600、115200、921600；stub / --no-stub；
  0x1000 / 0x4000 / 0x8000 小块）均未拿到完整数据：
  - stub 模式大数据量 -> `Serial data stream stopped / No more data to read`；
  - `--no-stub` -> 连接阶段就 `No serial data received`。
- 多次复位/读取之后，芯片进入**假死**：USB 串口节点仍在、设备仍在 USB 树，
 但 esptool 的 SYNC 不再得到回应（`Failed to connect: No serial data received`）。
  这与 Zero / One S 记录的协处理器/串口假死同类，需要物理断电才能恢复。
- MicroPython REPL 在 460800 / 115200 / 921600 / 230400 四个波特率下
  均无启动输出、无法打开 raw REPL，因此**暂时无法用 `esp.flash_read()` 兜底备份**。

**归因优先级**：
1. 14500 锂电电压偏高导致 USB 串口数据流噪声（用户改用普通 1.5V AA 可能更稳）——待验证；
2. XMC 内封 Flash 与该 esptool 版本/时序的兼容问题（之前在 Zero/One S 未见）；
3. 板上协处理器/应用占用 UART 造成假死。

### 10.4 仍未交付 / 下一步

仍未交付：4MB 完整备份、实测 GPIO、可上板运行的巡线程序、REPL 探针结果。

下一步（需用户做一次物理断电）：
1. 拔掉 USB，取出电池，等 5 秒，重新装回并插 USB；
2. **第一条命令直接做 4MB 备份**（连接+读在同一条命令内，不先跑 chip-id 造成复位）；
3. 若仍 `stream stopped`，请用户改用一节普通 1.5V AA 电池再试，验证电压假设；
4. 备份成功后再考虑写 `main.py`，并全程保持低占空比、架空电机的安全原则。

### 10.5 电压对比实验：单节 AA 反而连不上（2026-12-16 10:04）

用户按建议换成**一节普通 1.5V AA** 后复查：

- USB 重新枚举正常（`AlphaPi_MINI@14320000`，设备 id 变化说明全新上电）；
- 串口节点存在，但 `/dev/cu.usbmodemAlphaPi_MINI2` 在 115200 / 460800 下
  **持续 3 秒完全静默**，无任何启动输出；
- esptool 用 `default-reset` / `usb-reset` / `no-reset` 三种方式、
  各 2 次尝试连接，全部 `Failed to connect: No serial data received`；
- 首条命令直接"连接+备份"同样在连接阶段失败，没进入数据传输。

**结论——电压假设方向修正**：
- 单节 1.5V AA **电压不足**。ESP32-C3 工作要求约 3.0–3.6V，
  1.5V 无法让芯片正常启动（板上的灯亮不代表主芯片工作）。
- 一节 14500 锂电（3.7–4.2V）才是能让芯片达到工作电压的正确供电；
  之前它至少能让 esptool 读到完整芯片身份。
- 第 10.4 节"14500 电压偏高导致噪声"的怀疑**不成立**，予以推翻。
  Flash 读取 `stream stopped` 的真实原因另有其因（见下）。

**Flash 读取问题的重新归因**（14500 供电下）：连接/识别/stub 上传都成功，
只有大数据量传输中断——更可能是**串口数据流噪声/流控问题或 XMC Flash 时序兼容**，
而非供电电压。下一步在 14500 供电下尝试降低 esptool 传输块或换旧版工具验证。

### 10.6 决定性的现场观察：充电灯闪烁 = 电池电压低（2026-12-16 10:06）

用户观察到板子上的**充电指示灯在闪烁、并显示电压不足**。这一条现场信息非常关键：

- 充电灯的存在，证明板内集成**锂电池充电管理电路**，供电设计就是围绕可充电锂电（14500），
  普通一次性 AA 不在设计范围内（第 10.5 节已实测带不动）。
- 充电灯闪烁通常表示**正在充电或电量过低**。也就是说，之前时好时坏的连板表现，
  很可能不是板子故障，而是**那节 14500 电量不足、输出电压跌落**导致的：
  - 电量尚可时：串口有正常启动日志、`chip-id` 能读到完整身份；
  - 电量不足时：串口静默、esptool 连接阶段 `No serial data received`；
  - 临界电压下：连接/识别/stub 都成功，但读 Flash 数据流中断
    （`Serial data stream stopped`）——因为大数据传输最吃电压稳定性。
- 本次实测正好捕捉到这一"临界态"：先看到 ROM 启动日志 `load:0x403ce710 ... entry 0x403cc710`
  且 `chip-id` 成功，紧接着整片读 Flash 就因数据流中断失败；随后硬复位又回到静默。

**结论**：Flash 读取失败的首要嫌疑从"XMC 兼容/串口噪声"转为**电池电压不足**。
下一步必须先把 14500 充满电再测，不要在低电量下反复读写（可能造成数据损坏或假死）。

**给操作者的实用规则（已同步进科普文）**：
1. 玩这块板第一步是**保证电池有电**——充电灯闪烁就先充电。
2. 判断供电是否正常，不要只看板上的灯，要看**电脑能否稳定看到串口、读到芯片身份**。
3. 不要在低电量下反复连接/读 Flash/刷机。

### 10.7 电压充足下的复测：问题锁定为原生 USB 读 Flash 丢字节（2026-12-16 10:13）

用户确认电池满电后继续。这一轮把"电压不足"排除，得到更精确的结论：

- 串口偶尔能看到正常 ROM 启动日志 `load:0x403ce710,len:0x2a44 entry 0x403cc710`，
  `chip-id` 稳定成功（ESP32-C3 / 4MB XMC / MAC 34:cd:b0:43:dd:f0）。
- 但读 Flash 数据在 esptool 5.7.0 和临时换用的 4.7.0 下**都失败**，
  症状一致：`Corrupt data, expected 0x1000 bytes but received 0xffd bytes`
  （每 4096 字节块固定丢约 3 字节）或 `Serial data stream stopped`。
- 多次出现 `Stub is already running`——stub 长期驻留 RAM，复位方式清不掉。
- 逐块读取时，**第一块第一次就读到 0xffd**，之后芯片立即假死
  （后续全部 `No serial data received`），说明一次失败的读取会触发不可恢复状态。

**最终归因**：这块 Mini 用的是 ESP32-C3 **原生 USB Serial/JTAG**（USB 复合设备，
bDeviceClass 0xEF、Full Speed 12Mbps），在 esptool 读 Flash 的大块传输下
出现稳定的字节丢失；这不是供电、不是波特率、不是工具版本，而是**原生 USB 大数据读取的兼容问题**。
（对比：Zero 也是 C3，但用外部 USB-UART 芯片，备份从无此问题。）

**为此新增了稳健备份脚本** `code/host/mini_backup_robust.py`：
逐块 0x1000 读取 + 每块独立 MD5 校验 + 失败重试该块，思路是把偶发丢字节限制在单块。
但实测发现失败读取会让芯片假死，因此脚本的重试在无物理复位的情况下无法自动完成——
**脚本已写好并保留，待芯片重新上电后可再尝试**；若仍失败，需改用外部 USB-UART 适配器
（把 ESP32-C3 的 UART0 接出来）来读 Flash。

**当前明确边界（截至本轮）**：
- 已交付：身份、结构、玩法科普、结构图、安全探针、巡线模板、稳健备份脚本、
  以及"必须用 14500 且要有电""充电灯闪要先充电"等关键实测知识。
- 未交付：完整 4MB 备份、实测 GPIO/API、可上板运行的巡线程序。
- 阻塞点：原生 USB 读 Flash 丢字节 + 读失败后芯片假死；恢复需物理断电。

esptool 版本已恢复为 5.7.0，未污染 base 环境。

### 10.8 决定性突破：找到读 Flash 丢字节的真正参数（2026-12-16 10:20）

这一轮终于定位并解决了困扰多轮的核心问题。

**关键实验**：直接用 esptool 底层 READ_FLASH 命令，改变它的 `sector_size` 参数做对比：

```text
READ_FLASH 命令 data = struct.pack('<IIII', offset, length, sector_size, 64)

sector_size = 0x1000 (esptool 默认 FLASH_SECTOR_SIZE)  -> 失败：每块丢字节 0xffd / stream stopped
sector_size = 0x100                                    -> 失败：Packet content transfer stopped
sector_size = 0x40  (64 字节)                          -> 成功！4096/4096 完整 + digest 校验通过，0.19s
```

**根因**：不是供电、不是波特率、不是工具版本，而是 **READ_FLASH 命令的 `sector_size`
参数过大**，这块板的原生 USB Serial/JTAG 在 0x1000/0x100 的分帧下丢字节；
降到 **0x40** 后传输完全可靠。这是本项目的关键排障结论。

**佐证 Flash 内容有效**：用 0x40 成功读到两个位置，都带有效镜像头：
```text
offset 0x00000: e9 03 02 2f 10 c7 3c 40 ...   (magic e9=ESP image, 03=C3, 02=seg)
offset 0x10000: e9 06 02 2f 26 04 38 40 ...
```
说明 Flash 里有**有效固件**，不是空片；之前看到的 `entry 0x403cc710` 属正常 ROM 阶段日志。

**已修复脚本** `code/host/mini_backup_robust.py`：把 sector_size 从 `esp.FLASH_SECTOR_SIZE`
改为 `0x40`，分块读取 + 每块 digest 校验 + 失败重试。语法已验证通过。

**剩余障碍**：一次失败的读取（用错误 sector_size 测试时）会让芯片进入较深假死，
DTR/RTS 软复位这次未能恢复，需要物理断电一次。断电恢复后，用修复后的脚本
（sector_size=0x40）应可完成完整 4MB 备份，进而做 REPL/固件分析/GPIO 实测。

### 10.9 sector_size=0x40 并非稳定解，读操作本质是随机的（2026-12-16 11:10）

物理断电恢复后，用修复后的脚本（sector_size=0x40）跑完整备份，第一块仍失败
（`Packet content transfer stopped`）。为排查，完全复刻此前"成功"的参数
（sector=0x40, count=64, 单次读 0x1000, timeout=10），这次同样 `Serial data stream stopped`。

**结论修正（重要）**：此前把成功归因于 sector_size=0x40 是过度推断。更准确的描述是：
这块 Mini 的 ESP32-C3 **原生 USB Serial/JTAG 读 Flash 本质不稳定**——
同一参数、同一长度，有时读到完整 4096 并通过 digest（那次 0.19s），
有时直接 stream stopped。这是随机的底层传输问题，不能靠固定参数根除。
每次失败读取都会让芯片更深地假死，需要物理断电或 DTR 硬复位恢复。

**已确证的部分（不受读失败影响）**：
- 曾成功读到 Flash 头 `e9 03 02 2f ...` 与 `0x10000` 处 `e9 06 02 2f ...`，
  证明 Flash 内有有效 ESP32-C3 固件镜像，不是空片。
- 芯片身份、USB 枚举、供电条件（14500 且电量足）均已确认。

**务实建议**：不要再在这条原生 USB 上反复读取（收益低、风险高）。两条可行路线：
A. 用外部 USB-UART 适配器接 ESP32-C3 的 UART0（TX/RX/GND/EN+BOOT）读 Flash，
   绕开原生 USB；这是最可靠拿全量备份的方式，但需要额外硬件和接线。
B. 不追求全量备份，改为直接尝试从应用行为/已知 AlphaPi 生态推断玩法，
   并把"如何玩"写成以原理和安全实测步骤为主、以真机验证为辅的科普文（当前文档已接近这个目标）。

科普文与探索记录已经覆盖路线 B 的大部分内容；是否走 A 取决于是否愿意接入 USB-UART 硬件。

---

## 附录 A：USB-UART 转接板选购备忘（路线 A 备用，当前选择路线 B）

用户提供的候选：<https://...> 图中为 **CP2102 USB UART Board (Type C)**，
排针丝印大致为 `5V / GND / TXD / RXD / 3V3`，侧面另引 `RST`、`CTS`，板上有 3V3/5V 黄色跳线帽。

### A.1 用外部 USB-UART 读 Mini 的目的

绕开 ESP32-C3 原生 USB Serial/JTAG 读 Flash 不稳定的问题：
把转接板的 UART 接到 ESP32-C3 的 **UART0（TX/RX/GND）**，进下载模式再配合 EN/BOOT，
用外部串口芯片稳定地读全片、开 REPL、实测 GPIO。

### A.2 选型要点（来自乐鑫官方文档与公开选型指南）

1. **芯片**：CP2102 / CP2102N / CH340 / FT232 都支持 esptool。
   - CP2102 是乐鑫官方开发板（如 ESP32-PICO-KIT）也在用的方案，macOS 生态成熟。
   - ESP32 自动下载靠串口芯片的 **DTR + RTS** 两根控制线驱动 EN / BOOT（GPIO0），
     来源：esptool 官方文档 Boot Mode Selection。
2. **必须确认引出 DTR 和 RTS**：很多廉价模块只引 TX/RX/GND/VCC 四根线，
   缺 DTR/RTS 就无法一键自动下载，只能手动按键进下载模式。
   **本次候选板丝印是 RST/CTS，不确定是否等同于 DTR/RTS，购买前需向卖家确认**。
3. **电平必须 3.3V**：ESP32-C3 是 3.3V 逻辑，跳线帽选中 3.3V；
   5V 的 TX 直连会损坏或通信异常。CP2102 本体是 3.3V TTL，但部分模块把 TX 上拉到 5V，需留意。
4. **供电能力**：目标板由板上的 14500+充电电路供电，转接板不必给 Mini 供电，
   只接 TX/RX/GND 并共地即可；不要用它反向给 Mini 灌电。
5. **波特率**：CP2102 常见支持到 921600bps，够用。
6. **接线**：TXD↔RXD 交叉，GND 必须共地；进下载模式需把 BOOT(GPIO0) 拉低再给 EN 复位脉冲。

### A.3 9块9包邮靠不靠谱

公开资料结论：
- 假货泛滥程度 **FT232 ≫ CP2102 > CH340**；CH340 是国产低成本芯片，基本无人造假。
- CP2102 有一定**翻新片/打磨片**，多见于廉价模块；原装 Silicon Labs CP2102 裸片约 5–8 元，
  9.9 包邮一块成品板通常意味着非原装片或极低成本方案。
- 对"偶尔烧录/备份"这个用途，廉价片大多能工作；风险在驱动兼容与长期稳定性，
  以及个别商家用 CH340 冒充 CP2102。
- 验证方法：插电脑后看设备名是否为 "Silicon Labs CP210x USB to UART Bridge"，
  用系统信息看 VID/PID（CP210x 常见 VID 10C4），或读芯片丝印是否清晰规整。
- 建议：只是偶尔玩 → 9.9 的可以试，先看引脚是否含 DTR/RTS；
  要稳定长期用 → 选标价 15–30 元、明确标注原装 CP2102N 或 CH340C 的正规店铺。

### A.4 当前决定

用户手边暂无转接板，**选择路线 B**：以现有科普文、结构图、安全探针、巡线模板、
探索记录作为交付；真机 GPIO 实测与全片备份留待日后接入 USB-UART 后完成。

---

## 附录 B：如何在 Mini 板上找 UART0 测试点（路线 A 备用，2026-12-16 补）

用户提供了板的正反面高清实物图，用于评估"接入外部 USB-UART 后能否找到 UART0"。

### B.1 实物观察：没有丝印标出的 UART0

![Mini 电池面：核桃编程丝印、A/B 按键、扩展排针阵列、通讯口座](images/14-alphapi-mini-battery-side.jpg)

![Mini 电机面：循迹传感器、氛围灯、USB 口与版本号](images/15-alphapi-mini-motor-side.jpg)

- **电池面**（图 14）：主板中间是一大片约 6×5 的 2.54mm 扩展排针孔阵列，
  但**没有任何 TX/RX 丝印**，多半是给传感器/电机/LED 用的普通 GPIO；
  底部丝印有"电源灯 / 通讯口 / 左后 / 充电 / 右后"，
  旁边那个白色小座子**很可能是协处理器通信口，未必是 ESP32-C3 的 UART0**。
- **电机面**（图 15）：主要是两个电机、两个循迹探头、氛围灯和 USB 口焊盘，
  同样**看不到明确的 UART 测试点**。
- 结论：这块板默认用原生 USB 烧录，厂方没有把 UART0 丝印出来。
  走路线 A 不能靠丝印，必须靠测。

### B.2 找 UART0 TX 的可靠方法：上电抓 boot 日志扫脚法

原理：ESP32-C3 每次上电瞬间，UART0 的 TX 脚会输出一段 ROM 启动日志
（本项目此前在 USB 口抓到过 `load:0x403ce710 ... entry 0x403cc710`）。
用外部 USB-UART 的 RX 去逐个碰板上的过孔/排针，收到这串字的就是 TX。

步骤：

1. USB-UART 板设 **3.3V 电平**；它的 **RX** 接一根细探针，**GND 必须与 Mini 共地**；
   **不要**用转接板给 Mini 供电（Mini 自己有 14500 电池）。
2. 电脑打开串口工具，波特率 **115200, 8N1**。
3. 给 Mini **重新上电**（拔插电池或断电重启），上电瞬间用探针逐个轻碰可疑孔位：
   - 优先碰电池面那片扩展排针阵列的每个孔；
   - 其次碰板上零散的过孔、以及"通讯口"座子的各针。
4. 哪个孔能收到 `load:0x...` 或 `entry 0x...`，那个就是 **UART0 TX**。
5. 找到 TX 后，RX 通常是它**相邻**的孔。ESP32-C3 默认 UART0 是
   **TX = GPIO21、RX = GPIO20**，可据此缩小范围、并用回环测试验证。

### B.3 找 EN 与 BOOT（进下载模式所需）

外部 USB-UART 要一键下载，还需要 EN（复位）和 BOOT（GPIO0，进下载模式）：

- 同样用"上电抓日志"的思路定位：把 EN 拉低再释放，芯片会重新打印 boot 日志；
  把 BOOT 拉低同时给 EN 一个复位脉冲，芯片会进入下载模式。
- 一排排针里可先按序号标记，用万用表通断档配合探针，找出与芯片 EN/BOOT 相连的孔。
- 若找不到，也可**手动进下载模式**（把找到的 BOOT 孔接地再复位），
   牺牲一键下载的便利，但照样能用 esptool 读 Flash。

### B.4 注意事项

- 探针要细、手要稳，避免相邻孔短路；全程 3.3V，绝不能把 5V 接到 C3 引脚。
- 找不到也属正常：没有原理图、没有丝印，纯靠扫孔有不确定性。
  实在不行，最终手段是拆板查芯片引脚到过孔的走线（需显微镜/万用表，风险高）。
- 这些都属于**路线 A** 的工作。当前交付的**路线 B**（科普文、结构图、探针、
  巡线模板、探索记录）不依赖 UART0，可直接使用。

### B.5 USB-UART 选型的最新结论（承接附录 A）

用户询问微雪（Waveshare）48 元的 FT232 板：

- 微雪是有官网/Wiki/SKU/授权代理的正规品牌，48 元正落在原装 FT232 板正常价位
  （官网 FT232 板约 ¥43 不含税，CP2102 板约 ¥27），**基本可认定为原装、非假货**。
  假货靠的是"9.9 包邮 FT232"这种反常低价。
- 官网注明芯片为 **FT232RNL 或 FT232RL**（无铅版/经典版，功能一致，均原装 FTDI）。
- 该板丝印可见 `GND/VCC/TXD/RXD/RTS#/CTS#/DTR#/DSR#/DCD#/RI#/CBUS0~4/RESET#/5V/3V3`，
  **DTR# 与 RTS# 都有引出**，满足 ESP32 自动下载的关键条件。
- 唯一待实物确认：这些脚是"出厂焊好排针"还是"预留焊盘需自己焊"——不影响能否使用。
- 真伪验证：插电脑看设备名 `USB Serial Port` 且 VID = `0403` 即为原装 FTDI。
