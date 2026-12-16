# 会写字、会说话的小灯板：Alpha Pi Zero 从零开始

> 写给三年级以上（以及所有好奇的）小朋友的一篇入门科普。  
> 只讲 **Alpha Pi Zero（A/B/C 三键板）**，不掺和其他板子。  
> 读完你会知道：一块小小的板子，怎么把代码送进去、怎么滚 HELLO、怎么听按钮、怎么"开口说话"。

这篇故事按四层楼梯往上走，每一课都按"**做什么 → 怎么做 → 代码 → 每行意思 → 怎么运行 → 看到什么 → 为什么会这样**"的顺序讲：

1. **第 1 课**：只让点阵显示 HELLO，学会把代码上传并运行（第 1.1、1.2 节）。
2. **第 2 课**：让文字更听话，再加上按钮和声音（第二节到第七节）。
3. **第 3 课**：接上"红外眼睛"和"RGB 彩灯"，分三步做出会写字、说话、闪灯的迎宾小机器人（第八节）。
4. **第 4 课**：给板子刷上小智 AI，让它真的会"听"和"答"（第九节）。

> 想看看另一块四键彩屏板 One S 能玩什么？那篇单独放在 [`one-s-showcase.md`](one-s-showcase.md)，本文不混讲。



---

## 一、先认识一下这位"新同学"

桌上这块板子，名字叫 **Alpha Pi**。它个头不大，却像一个迷你小机器人：

- 正面那 **5×5 的小灯格**，是它的"脸"，可以点亮 25 颗小灯泡写字；
- 旁边三个按键 **A、B、C**，是它的"门铃"；
- 角落里的小喇叭，是它的"嘴巴"；
- 板子中间那颗黑色小芯片 **ESP32-C3**，是它的"大脑"；
- 还有一位藏在板子里的"小助手"（协处理器），专门帮大脑管理小灯和声音。

![Alpha Pi Zero 板子照片](../images/08-alphapi-zero.png)

*图：本文的主角 **Alpha Pi Zero**——上排 5×5 点阵、下排 A/B/C 三个按键、右侧 USB-C 口。*

![板子上的小队伍](board-map.svg)

大脑跑着一种叫 **MicroPython** 的简单程序。你可以把它想成一张"做事清单"：  
大脑不会自己瞎猜，它只是一步一步照着清单做——  
"让灯滚起来"、"看看按钮有没有被按"、"被按了就放一段录音"。

这块板子和电脑之间，只用一根 USB 线连接。  
电脑负责写清单、上传声音，板子负责照着做。

### 1.1 第 1 课：只让点阵显示 HELLO

**要做什么？** 我们先不做难的。这一课只做一件事：**让 5×5 小灯一直滚 "HELLO"**。  
不按键、不放声音，先把"写代码 → 上传 → 运行"这条小路走通。

**代码长这样**（文件：`../code/board/hello_only_c3.py`）：

```python
import time
import controlBoard as cb
from basic import DataStruct

hello = DataStruct("HELLO").StringValue()

while True:
    cb.led_show_string_async(hello)
    time.sleep_ms(3500)
```

**每一行都在说什么？**

- `import time`：借一个"计时器工具箱"，等一会儿要用。
- `import controlBoard as cb`：借"板子工具箱"，里面有点阵、按键、声音的工具。  
  给它起个小名叫 `cb`，后面写起来短。
- `from basic import DataStruct`：借一个"打包工具"，把文字打包成小灯能懂的信号。
- `hello = DataStruct("HELLO").StringValue()`：把 "HELLO" 打成一个包，取名叫 `hello`。
- `while True:`：让大括号里的三件事**永远重复**。
- `cb.led_show_string_async(hello)`：告诉小助手："滚一圈 HELLO。"  
  `async` 的意思是"我喊完就走，不在这儿傻等"。
- `time.sleep_ms(3500)`：等 3.5 秒。为什么要等？因为小助手滚一圈要一点时间，  
  等一圈快结束时再喊一次，字就不会滚到一半停住。

**怎样把代码送到板子上？**

> 下面命令在 **macOS / Linux** 电脑上运行。每一步都告诉你"为什么"。

**第 1 步：插上 USB 线**

把 Zero 用 USB 线接到电脑。看到板子有反应，说明电通了。  
**道理**：板子要先"醒过来"，电脑才找得到它。

**第 2 步：打开终端，进入项目文件夹**

**注意**：一下操作在Mac/Linux上运行，如果是在Windows上，需要修改路径和命令。

在电脑上打开"终端"（Terminal），输入 `cd` 加上项目文件夹路径，比如：

```bash
cd alpha-pi-one-s-port-report
```

**道理**：后面的脚本都放在这个文件夹里，先走进来，电脑才知道去哪儿找它们。

**第 3 步：确认板子的"门牌号"**

输入：

```bash
ls /dev/cu.usbmodemAlphaPi*
```

正常会看到类似：

```text
/dev/cu.usbmodemAlphaPi2
```

**道理**：电脑用不同的"门牌号"区分 USB 设备。看到 `AlphaPi2` 这个三键板，  
就说明找对 Zero 了；如果看到的是 `AlphaPi_ONES2`，那是另一块四键板，别搞混。

**第 4 步：上传并运行**

输入这一行：

```bash
conda activate alphapi   # 先进入本项目专属的"小房间"，具体见下方小纸条
python code/host/deploy_c3.py code/board/hello_only_c3.py
```

运行代码：

![deploy_c3_hello.gif](deploy_c3_hello.gif)

> 大人的小提醒：本机规定每个项目都用自己的 conda 环境，不在 base 里装包。  
> 若还没有 `alphapi`，先 `conda create -n alphapi python=3.11 -y` 再激活。

**道理**：这个脚本会替你做四件事——  
① 打断板子上正在跑的旧程序；  
② 打开一个叫 raw REPL 的"直接说话通道"；  
③ 把 `hello_only_c3.py` 写进板子的 `main.py`；  
④ 让板子复位，重新从 `main.py` 开始运行。  
板子每次上电都会先读 `main.py`，所以写进这里就等于"设好开机启动"。

**第 5 步：看结果**

点阵上应该出现滚动的 **HELLO**。等它滚完一圈，又会自动再来一圈。  
**道理**：`while True` 让板子不断重复"喊滚 → 等 3.5 秒"，所以它停不下来。

**第 6 步：改一个字再试一次（可选）**

用文本编辑器打开 `code/board/hello_only_c3.py`，把 `"HELLO"` 改成 `"HI"`，  
保存后再运行一次第 4 步的命令。板子就会滚 "HI" 了。  
**道理**：程序就是一张"做事清单"，改清单再重新上传，板子就会照新清单做。

**如果没成功怎么办？**

- 第 3 步看不到串口 → 检查 USB 线有没有插紧，再插一次。
- 上传后灯没动 → 确认第 4 步的命令是在项目文件夹里运行的，路径别打错。
- 板子好像"睡死"了 → 拔掉 USB 线，等几秒再插上，它就会重新开始。

走完这一课，你已经知道开发板子最重要的三步：**写清单 → 送进 main.py → 复位运行**。  
后面所有更厉害的例子，都是在这三步上添东西。

### 1.2 第 1 课（续）：HELLO 为什么会一直走？

上面我们把 HELLO 送上了灯格，可它凭什么能"一直"滚、不会滚一圈就停？

25 颗小灯泡排成 5 行 5 列。想显示一个字母，就按一张"格子图"把该亮的灯点亮；  
下一张格子图，就是字母往左挪了一格。一张一张快速换，看起来就像字在跑。

![滚动的字像一列小火车](hello-loop.svg)

关键在于清单最后那两行：

- `led_show_string_async(hello)` 只让小助手**滚一圈**就停，像个跑完一圈操场的同学；
- 大脑并没有傻站着等它跑完，而是等 3.5 秒后再**喊它一次**："再跑一圈！"

于是"滚一圈 → 歇一下 → 再喊它滚一圈"不断重复，字就永远走个不停。  
这种"我喊完就去做别的事，不在这儿干等"的做法，就是程序里常说的 **异步**——  
它不是让一件事变快，而是让大脑腾出手，好同时照看按钮。

**这正是第二课的关键**：正因为滚字被交给了小助手，大脑才有空去听按钮。  
第 2 课就在这个基础上加东西。

---

## 二、第 2 课：按一下按钮，让板子说话

**要做什么？** 在第 1 课"HELLO 一直滚"的基础上，再添一件事：  
**按 A 说 "诶"、按 B 说 "比"、按 C 说两遍"西"，而且灯要照滚不误。**

**怎么做？** 还是那三步：写清单 → 送进 `main.py` → 复位运行。  
只是清单里多了两样本事：① 一遍遍去看按钮；② 发现"刚被按下"就放一张声音卡片。

**代码长这样**（核心部分，完整版在 `../code/board/hello_keys_c3.py`）：

```python
import time
import controlBoard as cb
from basic import DataStruct

hello = DataStruct("HELLO").StringValue()
KEY_FILE = {"A": "A.dat", "B": "B.dat", "C": "C.dat"}

cb.led_show_string_async(hello)          # 让 HELLO 先滚起来
prev = [cb.keys[k].value() for k in ("A", "B", "C")]

while True:
    time.sleep_ms(100)                   # 歇 0.1 秒
    cur = [cb.keys[k].value() for k in ("A", "B", "C")]
    for i, k in enumerate(("A", "B", "C")):
        if cur[i] == 1 and prev[i] == 0:  # 从 0 变成 1 = 刚被按下
            cb.play(KEY_FILE[k])          # 放出对应那张声音卡片
    prev = cur
```

**每一行都在说什么？**

- `KEY_FILE = {"A": "A.dat", ...}`：一张"配对表"——A 键配 `A.dat` 这张声音卡片，B、C 同理。
- `cb.led_show_string_async(hello)`：先把滚字这活交给小助手（第 1 课学过的异步）。
- `prev = [...]`：先拍一张"三个按钮现在的状态"照片存起来。
- `while True:` + `time.sleep_ms(100)`：然后每隔 0.1 秒检查一遍，一秒大约查十次。
- `cur = [...]`：再拍一张"现在的状态"照片。
- `if cur[i] == 1 and prev[i] == 0`：把前后两张照片比一比，  
  只有"刚才没按、现在按了"（从 0 跳到 1）才算"刚被按一下"，这叫**上升沿**。
- `cb.play(KEY_FILE[k])`：把对应的声音卡片交给小助手，喇叭就念出字母。
- `prev = cur`：把这次的照片变成下次的"刚才"，接着往下查。

**怎么运行？** 和第 1 课一模一样，只换个文件名：

```bash
conda activate alphapi
python code/host/deploy_c3.py code/board/hello_keys_c3.py
```

**道理**：脚本照旧写进 `main.py` 并复位。声音卡片 `A.dat / B.dat / C.dat`  
事先已用上传工具存进板子，所以程序一按按钮就能拿出来放。

**会看到什么结果？** 灯格上的 HELLO 一直滚；你按 A 听到"诶"、按 B 听到"比"、  
按 C 听到"西——西"（两遍）；按住不放只会响一下，因为只认"刚按下"那一下。

那为什么按一下就会响？声音卡片又是怎么做出来的？接着看下面两节。

---

## 三、第 2 课（原理上）：按一下按钮，为什么会发出声音？

按钮就像家里的门铃。

- 没按的时候，电路断开，大脑读到 **0**（"没人按"）；
- 按下去的一瞬间，电路接通，大脑读到 **1**（"有人按！"）。

A、B、C 三个门铃各有一根自己的小电线，接到大脑的不同"手指"上：  
A 是 10 号手指，B 是 1 号手指，C 是 3 号手指。  
大脑每秒问这些手指大约 **10 次**："有人按吗？有人按吗？"

而且它只关心 **从 0 变成 1 的那一瞬间**。  
这叫"上升沿"，意思是"叮！刚被按下的这一下"。  
如果你一直按着不放，它不会一直叮咚——就像门铃只响一下，不会叫个没完。

![从按钮到声音的接力赛](press-to-sound.svg)

一旦大脑发现"叮！A 被按下了"，它就从自己的小柜子里拿出一张已经存好的"声音卡片"——  
名字叫 `A.dat`——递给小助手，说："放这个。"  
小助手把卡片翻译成声音，小喇叭就说出一声英文字母 **A**。  
B 和 C 也是同样的流程，只是拿出不同的卡片。

---

## 四、第 2 课（原理下）：声音卡片是怎么做出来的？

板子自己不会念书，所以我们先请了一位"播音老师"帮忙。

这位老师住在同一间屋子的电脑网络里，名字叫 **TTS 发音服务**，  
音色选的是 **news_f**（新闻主播阿姨）。  
我们给它一张写着字母的小纸条："A"。它就念出来，并生成一段声音文件。

![把声音装进小瓶子的配方](sound-recipe.svg)

可这里有个大坑：老师给的声音，装在一种"大盒子"里（普通的 WAV 文件）；  
板子的小喇叭只认它自己那种 **小瓶子**。盒子直接塞进去，声音会变成  
"滋滋滋——突突突"，像摩托车发动，完全听不清。

于是我们做了一次"倒装"：

1. 把老师念的声音，变成 **每秒 22050 小格**的单声道声音；
2. 每一小格只用 8 位数字记录（8bit unsigned，安静时是数字 128）；
3. 在最前面贴上一张 **46 字节的小标签**，告诉板子："这是 22050 格、单声道、8 位"。
4. 装好贴好，就是一张板子认识的声音卡片 `A.dat`。

调音量也很有趣：8 位声音以 **128** 为中心，像一根橡皮筋。  
把每个数字到 128 的距离拉长 **1.82 倍**，声音就变响了，而不需要老师重念一遍。

C 卡片还做了一个特别处理：把"西"念 **两遍**，中间空 **0.15 秒**。  
于是按 C 时听到的是："西 ——（停一下）—— 西"。像跟板子击掌两下。

---

## 五、一个差点把板子"问晕"的教训

最开始，程序每做完一件事就去问小助手："按钮怎样？按钮怎样？"  
问得太勤，问了很久以后，小助手累到不回答了，整块板子像睡着一样，  
只能拔掉 USB 线再插上，才能醒过来。

后来我们改了办法：**大脑自己去摸门铃的电线**  
（直接读取按钮对应的接口），不再一遍遍去问小助手。  
从那以后，板子一直稳稳地运行：灯照滚，按钮照听，声音照放。

### 那三根按钮线，到底连在谁身上？

看 `board-map.svg` 你会发现：A、B、C 三根线是**直接连到 ESP32-C3（大脑）**&#x7684;。  
这里有个好问题——这只是"代码上这样读"，还是"硬件上真的这样接"？

答案是：**硬件上真的就是直连，不是代码的障眼法。**

- 三个按键的引脚，在电路板上一根根直接焊到了 ESP32-C3 的 **10、1、3 号**接口上；  
  它们**并不**连到小助手（协处理器）身上。
- 小助手只负责两件事：滚小灯、放声音。它和大脑之间另有一根"内部电话线"（UART）。
- 所以代码写 `cb.keys["A"].value()`，就是大脑**亲自**去读自己那根 10 号手指，  
  跟小助手没关系——代码的做法，和硬件的连法是一致的。

那"问晕"又是怎么回事？最初用的那个办法叫 `Update()`：它读按钮没错，  
但每读一次还**顺手通过那根内部电话线，把整块板子的状态同步给小助手**。  
正是这个"顺手同步"太频繁，把小助手累趴下了。  
换成直接读 GPIO 后，大脑不再去敲小助手的门，问题就消失了。

> 给大人的准确说法（小学生可跳过）：  
> `controlBoard.Update()` 反编译后确认前 3 位就是 `keys['A/B/C'].value()`（GPIO 10/1/3，  
> PULL_DOWN，按下=1），按键硬件直连 ESP32-C3，**不经过协处理器**；协处理器只经 UART1  
> （TX=GPIO8 / RX=GPIO9，约 460800）负责点阵与音频。所谓"协处理器私有化按键"是 One S  
> 固件里的另一套机制，不适用于 Zero。高频调用 `Update()` 会累积使协处理器假死、串口无应答；  
> 当前程序全程不调 `Update()`，只直读 GPIO，稳定。详见  
> [`../EXPLORATION_2026.md`](../EXPLORATION_2026.md) 第 2 节。

这个小故事告诉我们：  
做程序不只要想"怎么做得到"，还要想"这样做久了会不会出问题"。  
就像跑步，冲刺很快，但要跑一整天，就得用能持久的节奏。

---

## 六、把整件事串起来

把板子接通电源后，故事是这样发生的：

1. 大脑醒来，念起清单：先让小灯开始滚 "HELLO"。
2. 大脑开始每 100 毫秒（0.1 秒）看一眼三个按钮。
3. 你按下 A：大脑发现 A 从 0 变成 1，拿出 `A.dat` 交给小助手。
4. 小喇叭说："诶！" 与此同时，小灯还在滚 "HELLO"。
5. 小助手滚完一圈停了；大脑等 3.5 秒再提醒它，于是字继续滚。
6. 你按 B、按 C，听到 "比"、"西——西"，灯还是没停。

这就是一块小灯板的日常：  
**眼睛在写字，手指在听门铃，嘴巴在说话，三件事同时发生。**

---

## 七、第 2 课总结：程序到底怎么跑？看一张流程图

![程序在 Alpha Pi Zero 里的运行流程图](program-flowchart.svg)

*图：程序流程图。源文件：[program-flowchart.svg](program-flowchart.svg)（用浏览器或 VS Code 单独打开可看大图）。*

照着图读一遍，就像跟着小人闯关：

1. **上电**：板子运行 `main.py`。
2. **先交代滚灯**：大脑喊一句"HELLO 开始滚"，就转身去管按钮了。
3. **进入循环**：每 100 毫秒问一次 A / B / C。
4. **有"刚按下"吗？** 有，就拿对应的声音卡片放给喇叭；没有，就跳过。
5. **到 3.5 秒了吗？** 到了，再喊小助手滚一圈；没到，就继续下一轮。
6. 不管刚才有没有按键、有没有滚灯，最后都 **回到循环开始**，所以它能一直工作。

注意看：滚灯和发音都发生在右边"小助手"那一侧，大脑只在中间做判断。  
这就是它能一心二用的秘密。

---

## 八、第 3 课：三步做出一个"迎宾小机器人"

前两课，Zero 都靠它自己身上的点阵、按键和喇叭玩。  
今天桌上又出现了两块小配件，像是给这位"新同学"装上了新器官：

- **一块黑色半球的板子**：背面印着 `INFRARED`，是它的**红外眼睛**（人体感应模块），插在 **P1** 口；
- **一块印着 1～14 号小灯圈圈的板子**：印着 `RGB`，是它的**彩灯板**，插在 **P2** 口。

![红外模块](../images/16-alphapi-infrared-module.jpg)

*图：红外模块（黑色半球是它的"眼睛"，背面印着 INFRARED v1.05）。*

![RGB 彩灯板](../images/18-alphapi-rgb-board.jpg)

*图：RGB 彩灯板，14 颗小灯摆成一圈，板上印着 1～14 的编号。*

**先看今天最后要做出来的样子**：有人走到板子跟前——

- 点阵屏滚出 **Welcome**；
- 小喇叭说 **"你好呀，欢迎欢迎"**；
- 14 颗 RGB 彩灯**一闪一闪**，像在拍手欢迎。

一口气把三件事都写完有点难，所以我们分**三小步**往上走：  
**第 1 步**学会用红外眼睛 → **第 2 步**让彩灯有规律地闪 → **第 3 步**把两者合起来。

### 8.1 先认一认 P1 和 P2

Zero 左边有两个小插口，一个叫 **P1**，一个叫 **P2**。  
板子的固件里记着一张对照表（`controlBoard.gpio = {1: 5, 2: 4}`），翻译过来就是：

| 插口 | 接到大脑的第几根"手指"（GPIO） | 我们这次插什么 |
| --- | --- | --- |
| P1 | 5 号 | 红外模块 |
| P2 | 4 号 | RGB 彩灯板 |

所以写程序时会看到这两个数字：**红外用 `"5"`，彩灯用 `"4"`**。  
插错了也没关系，把程序里的 5 和 4 对调一下就好。

### 8.2 第 1 步：让"红外眼睛"工作起来

**要做什么？** 先只玩红外模块。学会**选好端口**、写几行代码，  
运行之后看到**红外模块亮起来**——这说明端口选对了、模块开始工作了；  
再在黑色半球前挥挥手，看电脑上的数字从 0 跳到 1。

**代码长这样**（文件：`../code/board/ir_step1_c3.py`）：

```python
import time
import sensor
from basic import DataStruct

IR_PIN = "5"        # ← 选好端口：P1 口就是 5 号脚（P2 是 4 号）

while True:
    v = sensor.read_infrared_sensor(DataStruct(IR_PIN))   # 读一次红外：0=没人，1=有人
    print(v)                                            # 把结果打在电脑上看
    time.sleep_ms(200)                                  # 歇 0.2 秒，再读一次
```

**每一行都在说什么？**

- `import sensor`：借"感觉工具箱"，红外归它管。
- `IR_PIN = "5"`：**这一步最关键——选端口**。P1 口对应 5 号脚，所以填 `"5"`。  
  把它单独写成一个名字，等下想换口只改这一处。
- `sensor.read_infrared_sensor(DataStruct(IR_PIN))`：读这根脚的高低电平。  
  它告诉大脑一个数：**0 = 没动静，1 = 有人动**。
- `print(v)`：把结果打在电脑上，我们就能看见。
- `while True` + `time.sleep_ms(200)`：每 0.2 秒问一次，一直问下去。

**怎么运行？** 还是第 1 课那三步（写清单 → 送进 `main.py` → 复位运行）：

```bash
conda activate alphapi
python code/host/deploy_c3.py code/board/ir_step1_c3.py
```

**会看到什么结果？**

- 程序一跑起来，**红外模块上的小指示灯亮了**——端口选对，模块通上电、开始站岗；
- 电脑屏幕上不断打印 `0`；
- 在黑色半球前**挥挥手**，数字变成 `1`，过几秒又自己回到 `0`。

**小知识**：这个红外模块是个"人体红外感应"小门卫，它感觉的是**热乎乎的身体在动**，  
所以站着不动它可能没反应，**要挥挥手**。另外它刚插上电要**先安静十几秒"预热"**；  
一旦看到人，它会保持"1"大约 **5 秒**，然后自己回到 0。

**为什么会这样？** 我们反编译过板上的 `sensor.mpy`，这个函数其实很朴素：

```python
def read_infrared_sensor(pin_port_d):
    pin = Pin(DataStruct(pin_port_d).IntValue(), Pin.IN)
    return pin.value()
```

就是"把 5 号脚设成输入，读一下它是高还是低"。选端口，就是告诉它去读哪根手指。

### 8.3 第 2 步：接上 RGB 彩灯板，让它有规律地闪烁

**要做什么？** 把彩灯板插到 P2 口，**在第 1 步的代码上再添几行**，  
让 14 颗小灯亮起来，而且**有规律地一闪一闪**。

**代码长这样**（文件：`../code/board/ir_step2_c3.py`，标了 `新加` 的就是这次添的）：

```python
import time
import sensor
import actuator                          # 新加：借"动作工具箱"
from basic import DataStruct

IR_PIN = "5"        # P1 口：红外模块
RGB_PIN = "4"       # P2 口：RGB 彩灯板（新加）

# ↓↓↓ 下面这些是第 2 步新加的 ↓↓↓
actuator.InitNP(DataStruct(RGB_PIN))         # 认一认 P2 口上的 14 颗彩灯
actuator.SetBrightness(DataStruct("60"))     # 亮度 0～100


def clear():
    # 把 14 颗灯全部熄灭（程序里 0～13，对应板上的 1～14 号）
    for i in range(14):
        actuator.setPixelColor(DataStruct(str(i)), DataStruct(0))


while True:
    v = sensor.read_infrared_sensor(DataStruct(IR_PIN))   # 第 1 步的代码：还在读红外
    print(v)

    actuator.ShowRainbow()      # 新加：亮起一整圈彩虹
    time.sleep_ms(500)          # 等半秒
    clear()                     # 新加：全部熄灭
    time.sleep_ms(500)          # 再等半秒 —— 一闪一闪，很有规律
```

**新加的每一行都在说什么？**

- `actuator.InitNP(DataStruct("4"))`：`NP` 是彩灯串（NeoPixel）的缩写。  
  `"4"` 是 P2 口的 4 号脚——大脑在这里找到了 **14 颗** 串成一串的彩灯。
- `actuator.SetBrightness(DataStruct("60"))`：亮度调成 60，0 最暗、100 最亮。
- `def clear(): ...`：一个小帮手函数，把 0～13 共 14 颗灯都设成"黑色"（就是熄灭）。  
  注意彩灯板印着 1～14，但**程序从 0 开始数**，板上 1 号 = 程序里 0 号。
- `actuator.setPixelColor(第几颗, 颜色)`：颜色写成 `0xFF0000`（红）、`0x00FF00`（绿）、`0x0000FF`（蓝），  
  写 `0` 就是熄灭。
- `actuator.ShowRainbow()`：一次把 14 颗排成一道彩虹。

**怎么运行？** 换个文件名就行：

```bash
python code/host/deploy_c3.py code/board/ir_step2_c3.py
```

**会看到什么结果？** 彩灯板**亮半秒、灭半秒**，整整齐齐地闪个不停；  
终端还在照常打印红外的 0 / 1。两样本事各干各的，互不打扰。

**为什么会这样？** 循环里四句话轮流做：  
"亮彩虹 → 等 0.5 秒 → 全灭 → 等 0.5 秒"，然后从头再来。  
就像心跳"咚—停—咚—停"，**固定节奏重复，就叫做有规律地闪烁**。

### 8.4 第 3 步：合起来——有人出现，就一起欢迎

**要做什么？** 把前面两样本事和屏幕、喇叭合到一起：  
**只要红外发现"刚有人来"（从 0 跳到 1），就滚出 Welcome、说欢迎、闪彩灯。**

先用一张声音卡片。第 2 课讲过"声音卡片是怎么做出来的"——这次请"播音老师"（TTS 服务）  
念一句"你好呀，欢迎欢迎"，做成板子认得的 `welcome.dat`：

```bash
conda activate alphapi
python tools/make_voice.py "你好呀，欢迎欢迎" welcome --voice girl_jie --upload
```

它会合成、转成 22050Hz / 8bit 的板载 WAV、拼好 46 字节头，再传到板子上。  
电脑上留一份 `audio/welcome.dat`，板子上也有一份 `welcome.dat`。

**代码长这样**（文件：`../code/board/ir_rgb_c3.py`）：

```python
import time
import sensor
import actuator
import controlBoard as cb
from basic import DataStruct

IR_PIN = "5"        # P1 口：红外模块
RGB_PIN = "4"       # P2 口：RGB 彩灯板（14 颗灯）

actuator.InitNP(DataStruct(RGB_PIN))
actuator.SetBrightness(DataStruct("60"))
welcome = DataStruct("Welcome").StringValue()


def clear():
    # 把 14 颗灯全部熄灭（程序里 0～13，对应板上的 1～14 号）
    for i in range(14):
        actuator.setPixelColor(DataStruct(str(i)), DataStruct(0))


def do_welcome():
    """把三件欢迎的事打包在一起做一遍。"""
    cb.led_show_string_async(welcome)          # ① 屏幕滚出 Welcome
    cb.playAsync(DataStruct("welcome.dat"))    # ② 喇叭说"你好呀，欢迎欢迎"
    loop = cb.play_record_loop()               #    给小助手"打心跳"，声音才送得出去
    i = 0
    while i < 40:                             # ③ 声音说多久，彩灯就闪多久
        try:
            next(loop)                        # 送出一小段声音
        except StopIteration:                 # 声音送完了，停下来
            break
        if i % 2 == 0:
            actuator.ShowRainbow()             # 亮：一整圈彩虹
        else:
            clear()                            # 灭
        time.sleep_ms(150)
        i += 1
    clear()


clear()        # 开机先把灯全部关掉
was = 0        # 上一次看到的状态：0=没人

while True:
    cur = sensor.read_infrared_sensor(DataStruct(IR_PIN))
    if cur == 1 and was == 0:    # 刚刚有人来（上升沿，第 2 课学过）
        do_welcome()
    was = cur
    time.sleep_ms(100)           # 歇 0.1 秒，再看一次
```

**每一行都在说什么？**

- `welcome = DataStruct("Welcome").StringValue()`：把要滚的字先打包好。
- `def do_welcome(): ...`：把三件欢迎的事**打包成一个动作**，主循环喊一声就行。
- `cb.led_show_string_async(welcome)`：让小助手滚一圈 Welcome，喊完就走（第 1 课的异步）。
- `cb.playAsync(DataStruct("welcome.dat"))`：**点一下**声音卡片就返回，不在这儿干等，  
  所以彩灯能同时闪——这正是第 1.2 节"异步"的本事。
- `loop = cb.play_record_loop()` + `next(loop)`：声音要一小段一小段送给小助手，  
  每 `next` 一次就是给它"打一下心跳"。声音送完，这个任务就停了（`StopIteration`）。
- `if i % 2 == 0` 亮 / `else` 灭：奇偶交替，彩灯就一闪一闪；  
  **声音送完才停**，所以说话和闪灯是同时开始、同时结束的。
- `if cur == 1 and was == 0`：只在"刚有人来"的那一下触发，  
  跟第 2 课按按钮认"上升沿"是同一个道理——人站着不动，不会反复欢迎。

**怎么运行？**

```bash
python code/host/deploy_c3.py code/board/ir_rgb_c3.py
```

**会看到什么结果？** 一开机，彩灯全灭、安安静静；  
你把手伸到黑色半球前**挥一挥**——屏幕滚出 **Welcome**，喇叭说  
**"你好呀，欢迎欢迎"**，14 颗彩灯跟着一闪一闪；声音说完，灯也全灭，恢复站岗。

![三步走与一次欢迎的接力赛](ir-rgb.svg)

*图：上面是今天的三小步，下面是第 3 步里一次"欢迎"的接力赛。源文件：[ir-rgb.svg](ir-rgb.svg)。*

**为什么会这样？** 红外模块像门卫一样盯着"有没有人动"：有 → 1，没有 → 0。  
大脑每 0.1 秒看一次，一发现"刚才 0、现在 1"，就喊 `do_welcome()`：  
屏幕、喇叭、彩灯三路一起出发，又靠"打心跳"把声音和闪烁对齐。  
一块小灯板，就这样变成了会迎客的小机器人。

### 8.5 再试两道小挑战

- 把 `IR_PIN` 改成 `"4"` 再运行第 1 步：数字还会变吗？（插口选错，就读不到红外了。）
- 在第 3 步里把 `time.sleep_ms(150)` 改大一点，彩灯会闪得更慢还是更快？

---

## 九、第 4 课：给 Zero 刷上小智 AI

前两课里，板子照着我们写的小清单做事。还有另一种玩法：给它换一本"大书"——  
**小智 AI 固件**。刷好以后，按住 **C 键**说话，它就能听、能答，  
像对讲机里住了一个小伙伴。

> 这一课会动到板子的"大系统"，请一定要请大人一起操作。

**刷机前，先做两件准备**

> 如果运行命令时提示 `No module named esptool`，请大人用 conda 给它建一个独立的  
> "小房间"（虚拟环境），不要装在 conda 的 base 房间里，更不要装进电脑的系统 Python：
>
> ```bash
> conda create -n alphapi python=3.11 -y
> conda activate alphapi
> python -m pip install esptool
> ```
>
> 装好后，每次打开新终端都要先 `conda activate alphapi`，再执行下面的 `python -m esptool`。  
> 独立小房间只放这个项目用的工具，不会弄乱别的软件，也就不会出现那些依赖警告。

1. **备份旧系统**（请大人执行）。输入：
   ```bash
   python -m esptool --port /dev/cu.usbmodemAlphaPi2 --chip esp32c3 \
     read-flash 0x0 0x400000 zero_backup.bin
   ```
   **道理**：这会把板子现在的全部内容拍一张"照片"存到电脑上。  
   万一刷完不喜欢，还能照着照片还原。

   **如果报 `Failed to connect ... No serial data received`**：  
   意思不是命令写错了，而是板子没应答。先**拔掉 USB 线等几秒再插回去**，  
   然后重新输入上面的命令；Zero 不用按 BOOT 键。若还不行，检查是否有别的窗口  
   占着串口（关掉串口监视器/另一个终端），并且用的是 `/dev/cu.usbmodemAlphaPi2`  
   而不是 `/dev/tty...`。连 REPL 都没回显时，多半是协处理器假死，只能拔插 USB。
2. **一次只接一块板子**。

   **道理**：Zero 和 One S 的 USB 门牌号很像，电脑容易认错。  
   桌面上只留 Zero，才不会把固件刷到另一块板子上。

**开始刷小智 AI**

1. 用 **Chrome** 或 **Edge** 打开刷机器网页。  
   小智固件的仓库是 `github.com/shj4588/AlphaPi-STEM-XIAOZHI`  
   （仓库名沿用"STEM"，用的就是这块三键 Zero）。
2. 在网页里选串口 `/dev/cu.usbmodemAlphaPi2`，点开始刷入。
3. 等进度条慢慢走完，中间不要拔线。
4. 如果失败了，把 USB 线拔掉再插上，重新试一次。  
   Zero **不用按 BOOT 键**。

**刷完试一试**

按住 **C 键**说话，松开后听听小智有没有回答。  
这就是一块单片机板子最神奇的地方：同样的硬件，换一份程序，就变成了另一个"小伙伴"。

**想换回原来的程序怎么办？**

请大人执行：

```bash
python -m esptool --port /dev/cu.usbmodemAlphaPi2 --chip esp32c3 \
  write-flash 0x0 zero_backup.bin
```

**道理**：这是把刚才拍的"系统照片"贴回去，板子就回到刷机前的样子。

> 注意：小智 AI 这套固件是给 **Zero（三键、点阵板）** 用的。  
> 另一块 One S（四键、彩屏）要用另外的 4in1 固件，不能混刷。

---


## 十、自己也来试一试

- 按一按 A、B、C，听听三张声音卡片有什么不同。
- 按 C 的时候数一数：是不是听到两遍"西"？（对，C 卡片本来就录了两遍。）
- 按住 A 不放：它会一直念吗？（答案：不会，因为只认"刚按下"那一下。）
- 盯着小灯数一数：HELLO 滚完一圈后，是不是又自己开始了？
- 想一想：如果要把 HELLO 换成你的名字，需要改哪张"格子图"？
- 第 1 步里把 `IR_PIN` 换成 `"4"` 再运行：挥手时数字还会变吗？（端口选错啦。）
- 第 2 步里把两个 `sleep_ms(500)` 都改成 `200`：闪烁变快了还是变慢了？
- 第 3 步里在红外前挥挥手：数一数是不是同时发生了"Welcome、说话、闪灯"三件事？
- 改一改第 3 步的程序：把 `ShowRainbow()` 换成 `setPixelColor` 只点亮 1 号灯，看看会怎样？

想看另一块彩屏板 One S 能玩什么游戏？翻翻 [`one-s-showcase.md`](one-s-showcase.md)。

---

## 十一、给大人的一行小纸条

- 本机环境规则（长期有效）：**每个项目用 conda 建自己的环境，禁止污染 base**。
  本项目环境为 `alphapi`（`conda create -n alphapi python=3.11 -y` →
  `conda activate alphapi` → `python -m pip install esptool`），
  以上所有 `python ...` 命令都在激活后执行。

- 第 1 课代码：[`../code/board/hello_only_c3.py`](../code/board/hello_only_c3.py)
  —— 只滚动 HELLO，三行核心逻辑。
- 第 2 课代码：[`../code/board/hello_keys_c3.py`](../code/board/hello_keys_c3.py)
  —— 10 Hz 直读 `cb.keys[k].value()` 上升沿触发 `cb.play()`，
  每 3.5 秒重触发一次异步滚动。`C.dat` 是把"西"读两遍、中间插 0.15 秒静音拼成的，
  所以按 C 会听到两次 C 的读音。全程不调 `Update()`，避免协处理器假死。
- 第 3 课代码分三步：[`../code/board/ir_step1_c3.py`](../code/board/ir_step1_c3.py)（选端口读红外）、
  [`../code/board/ir_step2_c3.py`](../code/board/ir_step2_c3.py)（加彩灯规律闪烁）、
  [`../code/board/ir_rgb_c3.py`](../code/board/ir_rgb_c3.py)（合起来：Welcome + 欢迎语 + 闪烁）。
  红外接 P1（`read_infrared_sensor(DataStruct("5"))`）、彩灯接 P2（`InitNP(DataStruct("4"))`，14 颗灯）。
  声音卡片 `welcome.dat` 由 [`../tools/make_voice.py`](../tools/make_voice.py) 用 TTS 合成"你好呀，欢迎欢迎"生成，
  格式为 22050Hz/mono/8bit-unsigned、46 字节头（与板载 `hello.dat` 一致）。
  第 3 步用 `playAsync()` + `play_record_loop()` 心跳驱动，实现"声音与闪烁同时"，且全程不调 `Update()`。
  实测：红外读数 `0/1`，刚上电要预热十几秒，触发后保持 1 约 5 秒；彩灯板编号 1～14 对应程序 0～13。
- 第 4 课刷机资料见 [`../EXPLORATION_2026.md`](../EXPLORATION_2026.md) 第 3 节；
  完整调试记录见同一文件。
- 插图均为 SVG 源文件，与本文同目录，直接用浏览器或 VS Code 打开即可看大图。
