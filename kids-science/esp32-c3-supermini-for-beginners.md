# 一粒米里的小电脑：ESP32-C3 Super Mini 从零开始

> 写给三年级以上（以及所有好奇的）小朋友的一篇入门科普。
> 这一篇**只讲一块"素板"**：ESP32-C3 Super Mini。它上面没有屏幕、没有喇叭、没有按钮玩具，
> 却正是你手里那些 Alpha Pi 板子的"祖先模样"。
> 读完你会知道：这颗芯片从哪来、板上每根针是干什么的、怎么跟它说话、
> 怎么给它换本事、怎么让它连上 Wi-Fi，以及——为什么一块更小的 Alpha Pi 反而更厉害。

这篇故事按七层楼梯往上走：

1. **第一节**：故事时间——从 5 美元的 Wi-Fi 模块说起（这颗芯片的来龙去脉）。
2. **第二节**：认识这块板——芯片和板子不是一回事。
3. **第三节**：引脚，也就是板子的"手和脚"。
4. **第四节**：常规操作和第一批命令（学单片机必备）。
5. **第五节**：刷固件——给板子换一套本事。
6. **第六节**：联网——让小板子摸到互联网。
7. **第七节**：电源——从一根 USB 线到一块电池，顺便看懂 Alpha Pi 是怎么"长大"的。

> 想直接看能写字、会说话的板子？那是 [`zero-for-beginners.md`](zero-for-beginners.md)
> 和 [`one-s-for-beginners.md`](one-s-for-beginners.md) 的主角，本文先把地基讲清楚。

---

## 一、故事时间：一块本来只想当"配角"的芯片

### 1.1 一切从 5 美元开始

2008 年，一位叫**张瑞安**的工程师在中国上海创办了**乐鑫（Espressif）**。
2014 年，他们做出一颗叫 **ESP8266** 的芯片。

乐鑫本来的想法很朴素：做一个**给别的单片机"加 Wi-Fi"的小模块**。
就像给一个不会上网的机器人挂上一个对讲机——机器人是主角，对讲机只是配角，
用几句 `AT` 指令喊一喊就行了。当时别家的 Wi-Fi 模块要 10 美元以上，
而这颗只要 **5 美元**。

结果 2014 年 8 月 26 日，创客网站 Hackaday 发了一篇文章，
标题直白得很：《新芯片警报：ESP8266 Wi-Fi 模块，只要 5 美元》。
那篇文章的作者在开头自己写了一句玩笑话：

> "这篇文章发出两小时后，它就会成为英文世界搜索 ESP8266 的第一条结果。"

真的应验了。全世界的爱好者涌进来，扒着中文资料翻译、研究，然后发现了一件大事：

**这个"配角"里那颗 32 位 CPU，比当时很多人手里的 Arduino Uno（8 位）还强。**

于是大家把它反过来用：不再配单片机了，直接让它当主脑。
2014 年 10 月乐鑫放出 SDK（可以理解为"正式允许大家直接给芯片写程序"），
接着 Arduino、NodeMCU、MicroPython 全都移植了过来。

还有个特别暖的小故事：一位叫 **Ivan Grokhotkov** 的工程师先在业余时间
给 ESP8266 写了库，又把它移植进 Arduino IDE；2016 年乐鑫干脆把他请进公司，
让他负责软件平台。**一群爱好者"教会"了公司怎么写软件**，这在芯片圈是段佳话。

### 1.2 家族长大：一条时间线

| 年份 | 发生了什么 | 记住一句话 |
| --- | --- | --- |
| 2008 | 乐鑫在上海成立 | 故事开始 |
| 2013 | ESP8089（给平板、机顶盒用的 Wi-Fi 芯片） | 第一次练手 |
| **2014** | **ESP8266** 发布，被创客圈"反客为主" | 5 美元的 Wi-Fi 神话 |
| **2016** | **ESP32** 发布：双核、Wi-Fi + 蓝牙，还推出开发框架 ESP-IDF | 真正的"正牌"单片机 |
| 2019 | **ESP32-S2**：单核、43 个 GPIO、带 USB OTG，但**没有蓝牙**；同年乐鑫上市 | 专攻屏幕和安全的一支 |
| **2020.11** | **ESP32-C3** 公布：乐鑫**第一款 RISC-V 主芯片** | 今天这块板的大脑 |
| 2021 | C3 量产出货；S3、C2 等陆续登场 | 家族开枝散叶 |

> **彩蛋**：2019 年 6 月 13 日，一颗 ESP32 跟着 MAPHEUS-8 探测火箭**飞上了太空**
> （乐鑫官网新闻《乐鑫 ESP32 登入太空！》）。你桌上这块几厘米的小板子，
> 和真的上过太空的芯片是同一个家族。

### 1.3 RISC-V：一个"免费乐高"

C3 最特别的地方是它的大脑换了架构：**RISC-V**（读作 "risk-five"）。

2010 年，美国加州大学伯克利分校的 Krste Asanović 教授带着两位学生
Andrew Waterman、Yunsup Lee 做一个暑期项目，需要选一种"芯片听得懂的语言"（指令集）。
当时主流的两套都要授权、都很贵、都不让人改：x86 的说明书有 2900 多页，
Arm 则要花大钱买许可。于是他们决定自己做一套**免费、开放、谁都能用**的。

名字里的 **V 是罗马数字 5**，纪念伯克利 1980 年代做过的四代 RISC 处理器，
所以叫"第五代 RISC"。它基础指令**不到 50 条**，剩下的功能像乐高积木一样按需拼。
2015 年 RISC-V 基金会成立，乐鑫是创始成员之一。

这件事对咱们的意义特别实在：**不用交授权费，芯片就能做得很便宜**。
所以你才能用十几块钱，买到一块带 Wi-Fi、蓝牙、USB 的开发板。

### 1.4 名字怎么读：ESP32-C3FH4

芯片上印着一串字：`ESP32-C3`、`FH4P4P9130`、`502025`。重点看 **FH4**：

| 字母 | 意思 |
| --- | --- |
| **F** | Flash（存程序的"仓库"）**叠封在芯片肚子里** |
| **H** | 高温版（-40～105 ℃） |
| **4** | 仓库容量 **4MB** |

再往外一层，乐鑫家族的字母也有讲究（这是大家习惯的读法，不是官方逐字定义）：

- 没字母的 **ESP32**：2016 年的老祖宗；
- **S** 系列（S2/S3）：性能与人机交互，带屏幕、摄像头、USB OTG 接口；
- **C** 系列（C3/C6…）：**RISC-V + 低成本**，今天这块就是；
- **H** 系列：没有 Wi-Fi，专做 Thread/Zigbee 低功耗网络。

所以 **"ESP32-C3"** 翻译成人话就是：**乐鑫家、RISC-V、便宜好用的那一支**。

---

## 二、认识这块板：芯片 ≠ 板子

先分清两件事，这是学单片机第一个要搞明白的概念：

- **芯片**：中间那颗黑色小方块 `ESP32-C3FH4`，5×5 毫米，是"大脑"本身；
- **开发板**：把芯片焊在一块 PCB 上，再配上**供电、晶振、天线、USB 口、按键、引脚**，
  好让你能插线、能通电、能写程序。这块叫 **ESP32-C3 Super Mini**。

![ESP32-C3 Super Mini 正面](../images/19-esp32-c3-supermini-front.jpg)

*图：正面——顶部 USB-C、BOOT 与 RST 两颗按键、中间 ESP32-C3 芯片、40MHz 晶振、底部红色陶瓷天线。*

![芯片特写](../images/20-esp32-c3-supermini-chip.jpg)

*图：芯片丝印 `ESP32-C3 / FH4P4P9130`，FH4 就是"内置 4MB flash"。*

![背面丝印](../images/21-esp32-c3-supermini-back.jpg)

*图：背面印着 `V1601` 和 `ESP32-C3 Super Mini`，两侧数字就是 GPIO 编号。*

![板子地图](esp32-c3-supermini-board.svg)

*图：板子地图——每个引脚编号和它的本领。*

### 2.1 参数小卡片

| 项目 | 数值 | 打个比方 |
| --- | --- | --- |
| 大脑 | RISC-V 单核，最高 160 MHz | 一秒能数 1.6 亿下 |
| 程序仓库（Flash） | 4 MB，**在芯片肚子里** | 装得下几千张"做事清单" |
| 临时记忆（SRAM） | 400 KB | 桌面上摊开的地方 |
| 无线 | 2.4 GHz Wi-Fi 4 + 蓝牙 5 (LE) | 自带对讲机和耳机 |
| 引脚 | 13 个 GPIO 引出 | 13 只手 |
| USB | 原生 USB Serial/JTAG | 一根线既能送程序又能看日志 |
| 尺寸 | 约 22.5 × 18 mm | 比一枚一元硬币还小 |
| 深度睡眠 | 约 43 μA | 装电池能睡很久 |

**"原生 USB"是这块板最聪明的地方。** 以前的板子要多一颗 CH340 / CP2102
"翻译芯片"，把 USB 翻译成串口；C3 直接把这个翻译器做进了芯片里（占用 GPIO18/19），
所以板上少一颗芯片、成本更低、线也更简单。

> 但它只是个**固定功能**的 USB 设备：只能当串口和调试口，不能当 U 盘、
> 也不能反过来给别的板子当"USB 转串口线"用。这一点以后玩刷机时会很重要。

---

## 三、引脚：板子的"手和脚"

板子两侧各 8 个**半孔**（边缘那些半圆形的小金坑），可以直接插排针，
也能整块贴焊到别的板子上。丝印上的数字**就是 GPIO 编号**。

### 3.1 三类引脚

1. **电源脚**：`5V`（输入/输出）、`G`（地）、`3.3`（3.3V 输出）；
2. **普通 GPIO**：0～10、20、21，可以读高低电平、可以输出、可以复用成各种本领；
3. **要小心的 strapping 脚**：**GPIO2、8、9**。芯片每次复位会"偷偷看一眼"这几根脚的电平，
   决定怎么启动。GPIO9 接了 BOOT 键，按住它再复位就进"下载模式"。

### 3.2 一个脚能当好几种角色

ESP32-C3 有个 **GPIO 矩阵**，像插线板一样，能把几乎任何外设接到任何脚上：

| 本领 | 英文 | 能用来干嘛 | 板上常用脚 |
| --- | --- | --- | --- |
| 数字输入输出 | GPIO | 点灯、读按钮 | 任意 |
| 模拟输入 | ADC | 读光线、电位器、电池电压 | **0～4**（ADC1，靠谱） |
| 脉冲调光 | PWM / LEDC | 调亮度、舵机、蜂鸣器 | 全部 13 个脚 |
| 串行总线 | UART | 跟别的模块说话 | **20 = RX、21 = TX**（UART0） |
| 两线总线 | I2C | 接传感器、小屏幕 | 8 = SDA、9 = SCL |
| 四线总线 | SPI | 接彩屏、SD 卡 | 4 = SCK、5 = MISO、6 = MOSI、7 = SS（常见分配示例） |
| 灯带专用 | RMT | 精确时序，驱动 WS2812 彩灯 | 任意 |

> **实测补充（UART 那个"0"要说清楚）**：芯片硬件上，**UART0 固定是 20=RX、21=TX**，
> 上电的 ROM 日志也从这儿出去（见第八节）。但在 MicroPython 里，
> `UART(0)` 已经被 REPL / 系统日志占用了，直接写会报
> `OSError(-259, 'ESP_ERR_INVALID_STATE')`。想自己发串口数据，请改用
> **`UART(1, 115200, tx=21, rx=20)`**（实测可正常初始化并 `write()`）。
> 有 GPIO 矩阵，UART1 也能换到别的脚，比如默认的 `tx=10, rx=9`。

> 本项目里那块 **Alpha Pi RGB 彩灯板**用的就是这类灯带；
> 接在 Zero 上时走的是 `GPIO4`（P2 口），见 [`zero-for-beginners.md`](zero-for-beginners.md) 第八节。

### 3.3 逐脚速查

| 脚 | 主要本领 | 小提醒 |
| --- | --- | --- |
| `5V` | 电源输入（等于 USB 的 5V） | 别和 USB 同时从两处供电 |
| `G` | GND 地 | 任何接线都要共地 |
| `3.3` | 稳压后的 3.3V 输出 | 给传感器用，别拿来灌 5V |
| `0` `1` `3` | ADC1_CH0/1/3，最自由 | 新手首选 |
| `2` | ADC1_CH2 | strapping，复位时别拉低 |
| `4` | ADC1_CH4、SPI SCK | 模拟输入可靠 |
| `5` | SPI MISO、ADC2 | ADC2 不太可靠，且与 Wi-Fi 冲突 |
| `6` `7` | SPI 常用脚、JTAG MTCK/MTDO | 默认是 JTAG 信号脚，**不是 strapping**，当普通 GPIO 没问题 |
| `8` | I2C SDA、**板载蓝灯** | 蓝灯**低电平点亮**；strapping |
| `9` | I2C SCL、**BOOT 键** | 按住再复位 = 下载模式 |
| `10` | 普通 GPIO / PWM | 自由 |
| `20` | UART0 **RX** | 串口接收；MicroPython 里 UART0 已被 REPL 占用 |
| `21` | UART0 **TX** | 上电瞬间会打印启动日志（实测 `ESP-ROM:esp32c3-api1-20210207`、`load:0x...`、`entry 0x403cc710`）；编程请用 `UART(1)` |

### 3.4 为什么只有 13 只"手"

芯片本来有 22 个 GPIO，但：

- **GPIO11～17** 被拿去接**肚子里的 4MB Flash**（就像仓库的专用传送带）；
- **GPIO18 / 19** 被**原生 USB 的 D- / D+** 占用。

所以能引出来的只有 0～10、20、21 共 13 个。这不是偷工减料，
是"把东西塞进芯片里"换来的小巧——**正因为 Flash 和 USB 都进了芯片，
板子才能做到 22.5 × 18 mm**。

### 3.5 两条保命规则

1. **全部引脚都是 3.3V 逻辑，不耐 5V。** 接 5V 的传感器要加分压电阻或电平转换。
2. **`5V` 脚和 USB 口不要同时供电**，两边顶起来会打架。

---

## 四、常规操作与第一批命令

> 这一节的命令是**标准通用写法**（MicroPython / esptool 官方用法），并且
> **2026-12-17 已在这块 Super Mini 上逐条实测通过**（实测清单见 4.6 节）。
> 当时的环境：`esptool 5.7.0`、`mpremote 1.29.0`、刷入 `MicroPython v1.24.1 (ESP32_GENERIC_C3)`。
> 同一套命令在本仓库的 Alpha Pi 探索里也反复用过，
> 见 [`../EXPLORATION_ALPHA_PI_MINI.md`](../EXPLORATION_ALPHA_PI_MINI.md)。

### 4.1 先找到"门牌号"：端口

插上 USB 数据线（注意：**要能传数据的线**，有些线只能充电），然后：

```bash
ls /dev/cu.usbmodem*        # macOS
ls /dev/ttyACM*             # Linux
# Windows：设备管理器里看 COM 口
```

会看到类似 `/dev/cu.usbmodem143201` 的东西，这就是电脑给板子开的"窗口"。
以后所有命令里的 `--port` 都填它。

> **实测提示**：这串数字每次拔插、换 USB 口都可能变（我们这次实测时是
> `/dev/cu.usbmodem143201`，而 Alpha Pi Zero 是 `/dev/cu.usbmodemAlphaPi2`）。
> 所以别抄书上的端口名，**每次先跑一遍 `ls` 看当下的真实门牌号**。
> 这也正好是第 5.2 节"一次只接一块板"的原因——插几块就分不清了。

> 为什么 macOS / Linux **不用装驱动**？因为原生 USB Serial/JTAG 是标准 USB 设备，
> 系统自带驱动；Windows 10 以上也会自动装。这又是"翻译器做进芯片"的好处。

### 4.2 REPL：跟板子面对面说话

**REPL** 读作 "rep-l"，意思是"读一句、算一句、答一句"的交互式窗口。
用 `mpremote` 或 `screen` 进去：

```bash
python -m pip install mpremote esptool   # 建议在项目自己的 conda 环境里装
mpremote connect /dev/cu.usbmodem1101 repl
# 或者： screen /dev/cu.usbmodem1101 115200
```

看到 `>>>` 就成功了。按 **Ctrl-D** 软复位，**Ctrl-C** 打断正在跑的程序。

### 4.3 第一批该记的命令

```python
>>> help()                      # MicroPython 自带的小抄
>>> print("你好，小板子！")       # 让它说话
>>> import machine
>>> machine.freq()              # 看主频（160000000）
>>> import esp; esp.flash_size()  # 看仓库多大（实测 4194304 字节 = 4MB）
>>> import os; os.listdir()     # 看板上有哪些文件（刚刷好时是 ['boot.py']）

>>> from machine import Pin
>>> led = Pin(8, Pin.OUT)       # 板载蓝灯在 GPIO8
>>> led.value(0)                # 低电平 = 亮
>>> led.value(1)                # 高电平 = 灭

>>> import time
>>> while True:                 # 闪灯：亮半秒、灭半秒
...     led.value(0); time.sleep(0.5)
...     led.value(1); time.sleep(0.5)
```

`while True` 会一直转下去，REPL 就"占住了"。想停下来按 **Ctrl-C**，
看到 `>>>` 回来就能继续敲别的命令；按 **Ctrl-D** 是软复位（会打印 `MPY: soft reboot`）。

### 4.4 常用工具速查

| 工具 | 用来干嘛 | 典型命令 |
| --- | --- | --- |
| `esptool` | 认芯片、擦写/备份 Flash | `python -m esptool --port PORT chip-id` |
| `mpremote` | 传文件、进 REPL、跑程序 | `mpremote cp main.py :main.py`、`mpremote ls` |
| `screen` / `minicom` | 看串口日志 | `screen PORT 115200` |
| **Thonny** | 图形化 IDE，最适合刚入门 | 选 "MicroPython (ESP32)" 解释器即可 |
| Arduino IDE | 用 C++ 写 | 开发板选 `ESP32C3 Dev Module`，勾 **USB CDC On Boot** |

> 本项目自己也有一个串口小工具 `../code/host/mp_serial.py`，以及部署脚本
> `../code/host/deploy_c3.py`——它们是给 Alpha Pi 写的，但底层思路一模一样：
> **找到端口 → 送文件 → 复位运行**。

### 4.5 学单片机绕不开的四个词

- **GPIO**：General Purpose Input/Output，通用输入输出脚，板子的"手"。
- **高低电平**：3.3V 算"1/高"，0V 算"0/低"。所有数字世界的花招都是这两种状态。
- **上拉 / 下拉 / strapping**：按钮没按时，脚会"悬空"乱飘，需要电阻定一个默认值；
  芯片复位时还会专门看几根 strapping 脚决定怎么开机。
- **固件**：出厂就写进芯片的"底层本事"，相当于板子的本能；我们写的 `main.py` 是"清单"。

### 4.6 本板实测：这些命令都跑通了

2026-12-17 把这块 Super Mini 插上电脑，把本文的命令一条条真的敲了一遍。
下面这些**都是跑出来的结果**，不是猜的：

| 命令 / 操作 | 实测结果 |
| --- | --- |
| `ls /dev/cu.usbmodem*` | `/dev/cu.usbmodem143201`，免驱动直连 |
| `mpremote connect PORT repl` | 出现 `>>>`，敲 `print(1+1)` 得 `2` |
| `screen PORT 115200` | 也能进 REPL（`print(6*7)` → `42`）；退出按 Ctrl-A 再按 K |
| Ctrl-D / Ctrl-C | 软复位打印 `MPY: soft reboot`；Ctrl-C 能打断 `while True` 闪灯 |
| `machine.freq()` / `esp.flash_size()` | `160000000` / `4194304`（正好 4MB） |
| `os.listdir()` | 刚刷好是 `['boot.py']` |
| `Pin(8, Pin.OUT)` 点灯 | `value(0)` 亮、`value(1)` 灭，回读一致；闪 3 轮正常 |
| `mpremote ls / cp / rm` | 列文件、传 `:sm_main.py`、删除都成功 |
| `esptool chip-id / flash-id` | 认出 ESP32-C3、4MB、MAC，见 5.3 节 |
| `esptool read-flash / erase-flash / write-flash` | 备份、擦除、刷 MicroPython 全通过，见 5.3 节 |
| `network.WLAN(STA_IF)` | `scan()` 扫到 2 个 2.4G 网络、`ifconfig()` 全 0（未连时） |
| `network.WLAN(AP_IF)` | `config(ssid="C3-小课堂", password=...)` 成功 |
| `ADC(Pin(0~4))` / `PWM(10)` / `SoftI2C` / `SoftSPI` | 都能创建，ADC1 五个脚读得出数 |
| `UART(1, tx=21, rx=20)` | 可初始化并 `write()`；**`UART(0)` 不行**，见 3.2 节 |
| 硬复位 `machine.reset()` | 打印 `ESP-ROM:esp32c3-api1-20210207` + `load:0x...` + `entry 0x403cc710` |

> 只剩一处要你动手：5.4 节"按住 BOOT 点 RST"要亲手按键。
> `sta.connect()` 和 `ntptime.settime()` 已经配好一键脚本 `tools/wifi_setup.py`，
> 你在电脑上输入 Wi-Fi 名称和密码，它就直接让板子联网并顺便对时（密码不保存）；
> 串口这条流程已用故意输错的密码验证过，真密码由你自己输。
> 其余命令都在这块板上跑过了。完整实测记录见
> [`../EXPLORATION_2026.md`](../EXPLORATION_2026.md) 第 4.9 节。

---

## 五、刷固件：给板子换一套本事

### 5.1 为什么要刷

板子出厂可能跑 Arduino 程序、也可能跑 MicroPython。
**固件**就是这一整套底层系统。想换成 MicroPython（好写、好试），就要刷一次。
刷固件 = 把新系统写进那 4MB 的"仓库"里。

### 5.2 三条纪律（务必记住）

1. **先备份，再动手**：`read-flash` 把原厂内容存一份，刷坏了能救回来；
2. **一次只接一块板**：几块板同时插着，端口极容易认错；
3. **确认芯片型号和端口**：`chip-id` 先跑一遍，看清是 `ESP32-C3` 再写。

### 5.3 最基本的一组命令

```bash
PORT=/dev/cu.usbmodem143201   # 换成 4.1 节查到的真实端口！

# ① 认芯片：应看到 ESP32-C3 / 4MB flash / MAC 地址
python -m esptool --port $PORT chip-id
python -m esptool --port $PORT flash-id

# ② 备份整片 4MB（重要！）
python -m esptool --port $PORT --baud 460800 read-flash 0 0x400000 backup_4mb.bin

# ③ 擦干净
python -m esptool --port $PORT erase-flash

# ④ 写入 MicroPython 固件（去 micropython.org/download 搜 ESP32_GENERIC_C3）
python -m esptool --chip esp32c3 --port $PORT --baud 460800 \
  write-flash -z 0x0 ESP32_GENERIC_C3-20241129-v1.24.1.bin
```

写完后按 **RST**，再用 `mpremote ... repl` 进去，看到 `>>>` 就换脑成功。

> **这组命令的实测结果（2026-12-17，esptool 5.7.0）**：
> `chip-id` 认出 `ESP32-C3 (QFN32) rev v0.4`、`4MB Embedded Flash (XMC)`、
> `40MHz` 晶振、`USB mode: USB-Serial/JTAG`、MAC `e8:3d:c1:8e:4f:f0`；
> `flash-id` 报 `Manufacturer: 46 / Device: 4016 / 4MB`；
> `read-flash` 27.6 秒读满 4MB；`erase-flash` 0.7 秒；
> `write-flash -z` 6.1 秒写完 1779264 字节并 `Hash of data verified`。
>
> ⚠️ `chip-id` 会打印一行
> `WARNING: ESP32-C3 has no chip ID. Reading MAC address instead.`——
> **这不是出错**。C3 没有独立的芯片 ID，esptool 改读 MAC 地址，
> 所以第 8 节让你抄的正是这串 MAC。
>
> 板子出厂跑的是 Arduino/ESP-IDF 测试程序（串口一直打印 `ready to test...`）。
> 我们已把原厂 4MB 完整备份存为 `../firmware_bin/supermini_arduino_factory_4MB.bin`，
> 想还原只要 `python -m esptool --port $PORT write-flash -z 0x0 ../firmware_bin/supermini_arduino_factory_4MB.bin`。

### 5.4 卡住了怎么办

如果 `esptool` 报 `Failed to connect: No serial data received`：

1. 换一根**能传数据**的 USB 线；
2. **按住 BOOT 不放 → 点一下 RST → 松开 BOOT**，手动进下载模式再刷；
3. 换个 USB 口、把波特率降到 115200 再试。

> 这块板有 BOOT + RST 两颗实体键，**刷坏了随时能救**，特别适合练手。
> 相比之下，Alpha Pi 没有 BOOT 键，还多一颗协处理器，刷机要小心得多——
> 本仓库的 [`../EXPLORATION_2026.md`](../EXPLORATION_2026.md) 里就记着一次
> "协处理器假死、只能物理拔插"的教训。

---

## 六、联网：让小板子摸到互联网

有了 Wi-Fi，这块板就能查天气、报温度、被手机控制。MicroPython 里只要几行：

```python
import network, time
sta = network.WLAN(network.STA_IF)      # STA = 去连别人家的路由器
sta.active(True)

print(sta.scan())                       # 先看看周围有哪些 Wi-Fi
sta.connect("你家Wi-Fi名字", "密码")
while not sta.isconnected():
    time.sleep(0.5)
print("连上啦！我的地址是", sta.ifconfig())
```

`ifconfig()` 会给出四个东西：IP 地址、子网掩码、网关、DNS——
**IP 地址就是板子在互联网上的门牌号**。

不想在 REPL 里一行行敲？项目里有个"一键联网"小工具，在电脑终端跑：

```
python3 tools/wifi_setup.py
```

它会问你 Wi-Fi 名字和密码（输密码时屏幕上什么都不显示），
然后通过 USB 线把命令送进板子，替你完成 `connect()`，成功后还会
`ntptime.settime()` 对一次表，最后打印板子拿到的 IP。
要是没连上，它会把板子的状态码翻译成人话（例如"密码错误"），
再列出板子搜得到的 Wi-Fi 名字，帮你找原因。
**密码只在这一个程序的脑子里待一小会儿，不写文件、不存起来**，程序一关就没了。
（板子自己的芯片会记住最后一次连上的 Wi-Fi，那是硬件的小本本，跟电脑无关。）

连上之后可以做的小项目：

- `import ntptime; ntptime.settime()` —— 自动对时，做一个网络时钟；
- 起一个最简单的网页服务器，手机打开网页就能开关 GPIO8 那颗蓝灯；
- 把传感器读数发到家里的服务器上，做一个"窗台天气站"。

也可以反过来让它**自己开热点**（AP 模式）：

```python
ap = network.WLAN(network.AP_IF)
ap.active(True)
ap.config(ssid="C3-小课堂", password="12345678")
```

> **两个小提醒**：C3 只支持 **2.4 GHz** Wi-Fi，5 GHz 的路由器记得开双频合一或单独开 2.4G；
> ADC2（GPIO5）在 Wi-Fi 工作时读不准，模拟输入请用 GPIO0～4。
>
> **实测对上了**：`sta.scan()` 扫到的网络都在频道 9、11（都是 2.4 GHz）；
> `isconnected()` 为 False 时 `ifconfig()` 是全 0；
> AP 模式里中文名字 `C3-小课堂` 也能用。
> 另外 C3 上的 ADC2 有点"阴险"：Wi-Fi 开着时 `ADC(Pin(5)).read()` **照样能返回一个数**
> （我们实测拿到 3017），不会像老款 ESP32 那样直接报错，但那个数**不可信**——
> 这正是"读不准"的意思，所以还是乖乖用 GPIO0～4。

这正是一颗十几块钱的芯片最让人惊讶的地方：
**它有 CPU、有内存、有仓库、有 Wi-Fi 和蓝牙、有 13 只手，还能自己跑 Python。**
十几年前，这样一套东西要装满一整块电路板、花掉几百块。

---

## 七、电源：从一根 USB 线到一块电池

### 7.1 这块板的电怎么来

```
USB-C 的 5V ──► 板载 3.3V 稳压器（LDO）──► 芯片、Flash、蓝灯
                    │
                    └──► 3.3 脚：可以输出 3.3V 给传感器用
```

三种接法：

| 接法 | 怎么做 | 注意 |
| --- | --- | --- |
| 最省事 | 一根 USB-C 数据线 | 同时供电 + 传程序 |
| 用 5V 脚 | 从 `5V` 与 `G` 接 5V 电源 | **别和 USB 同时接** |
| 用电池 | 3.7V 锂电 → 稳压到 3.3V，或 5V 充电宝 → `5V` 脚 | 需要稳压/升压电路 |

ESP32-C3 芯片要 **约 3.0～3.6V** 才能正常工作。

> **一个真实的翻车例子**：在本仓库的 Mini 小车探索里，
> 有人试着用**一节 1.5V 的 AA 电池**供电，结果串口完全静默、
> esptool 连不上——因为 1.5V 根本不够。换成一节 **14500 锂电池（3.7～4.2V）**
> 才读到芯片身份。所以"板子上的灯亮"不等于"大脑醒着"。
> 详见 [`../EXPLORATION_ALPHA_PI_MINI.md`](../EXPLORATION_ALPHA_PI_MINI.md)。

另外，C3 深度睡眠只要约 **43 μA**（百万分之 43 安培），
配一节电池做"每小时醒一次报个温度"的小气象站，能跑很久很久。

### 7.2 Alpha Pi 是怎么"加上电"的

现在回头看你手里的 Alpha Pi。它们用的也是乐鑫这颗芯片，
但**多了太多要吃饭的家伙**：

| 要多喂电的东西 | 带来的麻烦 |
| --- | --- |
| 5×5 点阵 / 160×128 彩屏 | 需要稳定电流、屏幕背光驱动 |
| 喇叭 + 音频解码 | 瞬间电流大，要功放和滤波 |
| 协处理器 MCU | 又一颗芯片要供电、要复位 |
| 加速度计、按键、扩展口 | 上拉电阻、电平一致 |
| Mini 小车的两路电机、循迹探头 | 电机是大胃王，还得防它干扰大脑 |
| 电池与充电 | 需要**充电管理芯片**、升压/稳压、充电指示灯 |

于是第三方厂家的做法是：**在这颗基础芯片外面，再配一整套"后勤部队"**——

- **Zero / One S**：USB-C 供电，板内做稳压与电源管理，
  再用一颗**协处理器**专门管屏幕、声音、按键（大脑只管动脑筋）；
- **Mini 小车**：一节 **14500 锂电** + 充电管理（板面丝印就有"充电"字样），
  升压/稳压到 3.3V，还得给电机单独留出电流通道。

### 7.3 越小，反而越强

现在把两块板并排想一想：

| | Super Mini（基础板） | Alpha Pi（教育板） |
| --- | --- | --- |
| 大脑 | ESP32-C3 | 同款家族芯片（Zero/Mini 是 C3，One S 是 S2） |
| 板载设备 | 1 颗蓝灯、2 颗按键、USB 口 | 屏幕/点阵、喇叭、多个按键、加速度计、电池、电机、彩灯扩展口 |
| 帮忙的芯片 | 无 | **多一颗协处理器** |
| 引脚 | 13 个 GPIO 全引出、有丝印 | 只留 P1/P2 两个扩展口 |
| 适合 | 学原理、练刷机、随便折腾 | 直接上课、做作品 |

**基础板像一间空房子**：管子、电线、接口全露在外面，你想接什么就接什么，
最适合弄明白"电从哪来、脚怎么用、程序怎么进"。

**Alpha Pi 像把整栋楼塞进了同一个小小的房子里**：
稳压器、充电芯片、协处理器、屏幕驱动、功放、天线、电池、外壳……
全都被安排得整整齐齐，还给你留了两个 P1/P2 插口接着往外扩。

它个头没大多少，能做的事却多得多——会写字、会说话、会唱歌、会看人、
会跑、会联网。这不是因为它的芯片更神奇，而是因为**工程师把一整个电子实验室
压缩、叠放、排布进了那块小板子**，还写好了 `controlBoard`、`actuator`、`sensor`
这些现成的积木，让你上课时只要专心想"我要做什么"，不用先焊一星期电路。

> 所以学习顺序也刚好是这样：**先认识这块露着引脚的素板，
> 再去玩把一切都藏好的 Alpha Pi**。知道了地基，才更懂楼上那栋楼有多厉害。

---

## 八、自己也来试一试

- 找到你电脑上的端口，用 `chip-id` 认一次芯片，把 `ESP32-C3` 和 MAC 地址抄下来。
- 在 REPL 里让 GPIO8 的蓝灯闪起来；把 `sleep(0.5)` 改成 `0.1`，看看变化。
- `sta.scan()` 看看你家周围有多少个 Wi-Fi；数一数有几个是 2.4 GHz。
- 想一想：如果把这块板的 `20`/`21` 两根针接到别的板子上，它们能干什么？
  （提示：UART0 的 RX/TX，上电时 21 会打印启动日志——这正是
  [`../EXPLORATION_ALPHA_PI_MINI.md`](../EXPLORATION_ALPHA_PI_MINI.md) 附录 B
  里"找 UART0 测试点"要找的东西。）
- 拿一块 Alpha Pi 零号板对照看看：它的"后勤部队"都藏在哪儿？

---

## 九、给大人的一行小纸条

- 本文的定位是**基础板科普**：历史与命名、引脚、标准命令、刷机、联网、供电。
  三张实物照片在 `../images/19~21-*.jpg`，引脚图为 `esp32-c3-supermini-board.svg`。
- 历史年份以乐鑫官网里程碑/新闻页为准：ESP8266=2014、ESP32=2016、
  ESP32-S2=2019 发布（2020 量产）、ESP32-C3=2020-11-27 公布（2021 量产）。
  RISC-V 起点为 2010 年 UC Berkeley，读作 risk-five；`ESP32-C3FH4` 中
  F=封装内 Flash、H=高温、4=4MB。C/S/H/P 的字母定位是行业通行读法，非官方逐字定义。
- 引脚与电气参数来自 ESP32-C3 数据手册及多份 Super Mini 引脚资料：
  13 个 GPIO（0～10、20、21）、GPIO8 蓝灯低电平点亮、GPIO9=BOOT、
  strapping 脚为 2/8/9、GPIO18/19 为 USB D-/D+、11～17 接封装内 Flash、
  全部 3.3V 不耐 5V、ME6211 类 LDO、深睡约 43 μA。
- 命令均为 MicroPython / esptool / mpremote 官方标准用法；**2026-12-17 已在本板逐条实测**
  （环境：esptool 5.7.0 / mpremote 1.29.0 / MicroPython v1.24.1 ESP32_GENERIC_C3），
  清单见 4.6 节，详细记录见 [`../EXPLORATION_2026.md`](../EXPLORATION_2026.md) 第 4.9 节。
  `sta.connect()` / `ntptime.settime()` 由 [`../tools/wifi_setup.py`](../tools/wifi_setup.py)
  一键完成（密码现输现用、不落盘，串口流程已用错误密码验证）；
  5.4 手动按键进下载模式仍需动手。
- 出厂 Arduino 固件的完整备份已存在 `../firmware_bin/supermini_arduino_factory_4MB.bin`
  （SHA-256 `9a4b8a00…8daa`）；**板子当前跑的是 MicroPython v1.24.1**，
  要还原出厂状态用 5.3 节末尾那条 `write-flash` 命令即可。
  给小朋友上手前，仍建议先跑一次 `chip-id` 与 `read-flash` 建立安全边界。
- 供电部分引用了本仓库 Mini 探索的实测教训：单节 1.5V AA 电压不足、
  14500 锂电（3.7～4.2V）才够；Alpha Pi 的协处理器与板载设备见
  [`../README.md`](../README.md) 与 [`../EXPLORATION_2026.md`](../EXPLORATION_2026.md)。
