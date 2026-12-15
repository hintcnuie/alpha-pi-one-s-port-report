# 会写字、会说话的小灯板：Alpha Pi 是怎么跑起来的？

> 写给三年级（以及所有好奇的）小朋友的一篇科普小故事。
> 讲的是 **Alpha Pi Zero（A/B/C 三键板）**，不是另一块 Alpha Pi One S（A/B/C/D 四键板）。
> 读完你会知道：一块小小的板子，怎么一边滚字母、一边听按钮、一边“开口说话”。

这篇故事按三层楼梯往上走：

1. **第 1 课**：只让点阵显示 HELLO，学会把代码上传并运行（第一节后半部分）。
2. **第 2 课**：让文字更听话，再加上按钮和声音（第二到七节）。
3. **第 3 课**：给板子刷上小智 AI，让它真的会“听”和“答”（第八节）。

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

⚠️ 顺便认一下另一块板子：下面这张是 **Alpha Pi One S**。
它有 **四个按键 A/B/C/D**，还有一块彩色屏幕；
本文的主角 Zero 只有三个按键和 5×5 小灯格。别把它们认错啦。

![Alpha Pi One S 板子照片](../images/07-alphapi-one-s.jpg)

*图：Alpha Pi One S——四键、彩屏、带红外小窗；不是本文的 Zero。*

### 1.1 第 1 课：只让点阵显示 HELLO

我们先不做难的。这一课只做一件事：**让 5×5 小灯一直滚 "HELLO"**。
不按键、不放声音，先把“写代码 → 上传 → 运行”这条小路走通。

**这段代码长这样**（文件：`../code/board/hello_only_c3.py`）：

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

- `import time`：借一个“计时器工具箱”，等一会儿要用。
- `import controlBoard as cb`：借“板子工具箱”，里面有点阵、按键、声音的工具。
  给它起个小名叫 `cb`，后面写起来短。
- `from basic import DataStruct`：借一个“打包工具”，把文字打包成小灯能懂的信号。
- `hello = DataStruct("HELLO").StringValue()`：把 "HELLO" 打成一个包，取名叫 `hello`。
- `while True:`：让大括号里的三件事**永远重复**。
- `cb.led_show_string_async(hello)`：告诉小助手：“滚一圈 HELLO。”
  `async` 的意思是“我喊完就走，不在这儿傻等”。
- `time.sleep_ms(3500)`：等 3.5 秒。为什么要等？因为小助手滚一圈要一点时间，
  等一圈快结束时再喊一次，字就不会滚到一半停住。

#### 怎样把代码送到板子上？

> 下面命令在 **macOS / Linux** 电脑上运行。每一步都告诉你“为什么”。

**第 1 步：插上 USB 线**

把 Zero 用 USB 线接到电脑。看到板子有反应，说明电通了。
**道理**：板子要先“醒过来”，电脑才找得到它。

**第 2 步：打开终端，进入项目文件夹**

在电脑上打开“终端”（Terminal），输入 `cd` 加上项目文件夹路径，比如：

```bash
cd /Users/你的名字/Document-Local/dev/alpha-pi-one-s-port-report
```

**道理**：后面的脚本都放在这个文件夹里，先走进来，电脑才知道去哪儿找它们。

**第 3 步：确认板子的“门牌号”**

输入：

```bash
ls /dev/cu.usbmodemAlphaPi*
```

正常会看到类似：

```text
/dev/cu.usbmodemAlphaPi2
```

**道理**：电脑用不同的“门牌号”区分 USB 设备。看到 `AlphaPi2` 这个三键板，
就说明找对 Zero 了；如果看到的是 `AlphaPi_ONES2`，那是另一块四键板，别搞混。

**第 4 步：上传并运行**

输入这一行：

```bash
conda activate alphapi   # 先进入本项目专属的“小房间”，具体见下方小纸条
python code/host/deploy_c3.py code/board/hello_only_c3.py
```

> 大人的小提醒：本机规定每个项目都用自己的 conda 环境，不在 base 里装包。
> 若还没有 `alphapi`，先 `conda create -n alphapi python=3.11 -y` 再激活。

**道理**：这个脚本会替你做四件事——
① 打断板子上正在跑的旧程序；
② 打开一个叫 raw REPL 的“直接说话通道”；
③ 把 `hello_only_c3.py` 写进板子的 `main.py`；
④ 让板子复位，重新从 `main.py` 开始运行。
板子每次上电都会先读 `main.py`，所以写进这里就等于“设好开机启动”。

**第 5 步：看结果**

点阵上应该出现滚动的 **HELLO**。等它滚完一圈，又会自动再来一圈。
**道理**：`while True` 让板子不断重复“喊滚 → 等 3.5 秒”，所以它停不下来。

**第 6 步：改一个字再试一次（可选）**

用文本编辑器打开 `code/board/hello_only_c3.py`，把 `"HELLO"` 改成 `"HI"`，
保存后再运行一次第 4 步的命令。板子就会滚 "HI" 了。
**道理**：程序就是一张“做事清单”，改清单再重新上传，板子就会照新清单做。

**如果没成功怎么办？**

- 第 3 步看不到串口 → 检查 USB 线有没有插紧，再插一次。
- 上传后灯没动 → 确认第 4 步的命令是在项目文件夹里运行的，路径别打错。
- 板子好像“睡死”了 → 拔掉 USB 线，等几秒再插上，它就会重新开始。

走完这一课，你已经知道开发板子最重要的三步：**写清单 → 送进 main.py → 复位运行**。
后面所有更厉害的例子，都是在这三步上添东西。

---

## 二、第 2 课（上）：HELLO 为什么会一直走？

25 颗小灯泡排成 5 行 5 列。想显示一个字母，就按一张"格子图"把该亮的灯点亮；
下一张格子图，就是字母往左挪了一格。一张一张快速换，看起来就像字在跑。

![滚动的字像一列小火车](hello-loop.svg)

难点来了：**大脑还要盯着按钮，不能只顾着看灯。**

所以这里用了一个聪明的办法：

1. 大脑把"滚 HELLO"这件事交给小助手：**"你去滚，我去看按钮。"**
2. 小助手滚完一圈就停下来（像跑完一圈操场的同学）。
3. 大脑每 **3.5 秒**再提醒它一次：**"继续跑！"**

这样，小灯一直滚，大脑一直有空照看按钮。
两件事同时进行，谁也不耽误谁。这就是程序里常说的 **"异步"**——
不是让一件事变快，而是让两件事能一起做。

---

## 三、第 2 课（中）：按一下按钮，为什么会发出声音？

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

## 四、第 2 课（下）：声音卡片是怎么做出来的？

板子自己不会念书，所以我们先请了一位"播音老师"帮忙。

这位老师住在同一间屋子的电脑网络里，名字叫 **TTS Gateway**，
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

最开始，大脑每做完一件事就去问小助手："按钮怎样？按钮怎样？"
问得太勤，问了很久以后，小助手累到不回答了，整块板子像睡着一样，
只能拔掉 USB 线再插上，才能醒过来。

后来我们改了办法：**不去反复问小助手，自己去摸门铃的电线**
（直接读取按钮对应的接口）。
从那以后，板子一直稳稳地运行：灯照滚，按钮照听，声音照放。

这个小故事告诉我们：
做程序不只要想"怎么做得到"，还要想"这样做久了会不会出问题"。
就像跑步，冲刺很快，但要跑一整天，就得用能持久的节奏。

---

## 六、把整件事串起来

把板子接通电源后，故事是这样发生的：

1. 大脑醒来，念起清单：先让小灯开始滚 "HELLO"。
2. 大脑开始每 100 毫秒看一眼三个按钮。
3. 你按下 A：大脑发现 A 从 0 变成 1，拿出 `A.dat` 交给小助手。
4. 小喇叭说："诶！" 与此同时，小灯还在滚 "HELLO"。
5. 小助手滚完一圈停了；大脑等 3.5 秒再提醒它，于是字继续滚。
6. 你按 B、按 C，听到 "比"、"西——西"，灯还是没停。

这就是一块小灯板的日常：
**眼睛在写字，手指在听门铃，嘴巴在说话，三件事同时发生。**

---

## 七、第 2 课总结：程序到底怎么跑？看一张流程图

<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 680" role="img" aria-label="Alpha Pi Zero 程序流程图：上电后启动异步滚动，然后每 100 毫秒读按键，按 0 到 1 的上升沿播放声音，每 3.5 秒重新触发滚动">
  <defs>
    <marker id="af" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">
      <path d="M0,0 L10,5 L0,10 z" fill="#4b5563"/>
    </marker>
    <marker id="ab" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">
      <path d="M0,0 L10,5 L0,10 z" fill="#2563eb"/>
    </marker>
    <style>
      .t { font-family: "PingFang SC", "Microsoft YaHei", "Noto Sans CJK SC", sans-serif; }
      .title { font-size: 30px; font-weight: 700; fill: #1f2937; }
      .sub { font-size: 17px; fill: #4b5563; }
      .lab { font-size: 16px; font-weight: 600; fill: #1f2937; }
      .small { font-size: 13px; fill: #4b5563; }
      .note { font-size: 15px; fill: #374151; }
      .ar { stroke: #4b5563; stroke-width: 2.3; fill: none; marker-end: url(#af); }
      .bus { stroke: #6b7280; stroke-width: 2.3; fill: none; }
      .blue { stroke: #2563eb; stroke-width: 2.3; fill: none; marker-end: url(#ab); }
      .yes { font-size: 13px; font-weight: 700; fill: #15803d; }
      .no { font-size: 13px; font-weight: 700; fill: #b91c1c; }
    </style>
  </defs>
  <rect width="960" height="680" fill="#ffffff"/>
  <text class="t title" x="40" y="48">程序在 Alpha Pi Zero 里怎么跑？</text>
  <text class="t sub" x="40" y="76">蓝色框是“大脑”在做的事；右边的小喇叭和小灯，是大脑叫小助手完成的</text>

  <!-- 启动阶段 -->
  <g class="t">
    <rect x="60" y="108" width="120" height="52" rx="12" fill="#f3f4f6" stroke="#9ca3af"/>
    <text class="lab" x="92" y="140">上电</text>

    <rect x="230" y="108" width="160" height="52" rx="12" fill="#dbeafe" stroke="#3b82f6" stroke-width="2"/>
    <text class="lab" x="250" y="140">运行 main.py</text>

    <rect x="440" y="108" width="210" height="52" rx="12" fill="#dbeafe" stroke="#3b82f6" stroke-width="2"/>
    <text class="lab" x="458" y="140">启动 HELLO 异步滚动</text>

    <rect x="700" y="108" width="180" height="52" rx="12" fill="#dbeafe" stroke="#3b82f6" stroke-width="2"/>
    <text class="lab" x="718" y="140">记下按键初始状态</text>
  </g>
  <path class="ar" d="M180 134 L226 134"/>
  <path class="ar" d="M390 134 L436 134"/>
  <path class="ar" d="M650 134 L696 134"/>

  <!-- 主循环 -->
  <g class="t">
    <rect x="60" y="230" width="130" height="52" rx="12" fill="#eff6ff" stroke="#2563eb" stroke-width="2"/>
    <text class="lab" x="82" y="262">循环开始</text>

    <rect x="240" y="230" width="120" height="52" rx="12" fill="#eff6ff" stroke="#2563eb" stroke-width="2"/>
    <text class="lab" x="258" y="262">等 100 ms</text>

    <rect x="410" y="230" width="160" height="52" rx="12" fill="#eff6ff" stroke="#2563eb" stroke-width="2"/>
    <text class="lab" x="428" y="262">读 A / B / C 电平</text>

    <rect x="630" y="220" width="130" height="72" rx="12" fill="#fef3c7" stroke="#f59e0b" stroke-width="2"/>
    <text class="lab" x="646" y="250">刚被按下？</text>
    <text class="small" x="646" y="274">0 → 1 上升沿</text>

    <rect x="800" y="230" width="130" height="52" rx="12" fill="#ecfdf5" stroke="#10b981" stroke-width="2"/>
    <text class="lab" x="816" y="262">选声音卡片</text>

    <rect x="800" y="320" width="130" height="52" rx="12" fill="#ecfdf5" stroke="#10b981" stroke-width="2"/>
    <text class="lab" x="816" y="352">cb.play()</text>

    <rect x="800" y="410" width="130" height="52" rx="12" fill="#d1fae5" stroke="#10b981" stroke-width="2"/>
    <text class="lab" x="816" y="442">喇叭说话</text>

    <rect x="630" y="330" width="130" height="52" rx="12" fill="#f9fafb" stroke="#9ca3af"/>
    <text class="lab" x="652" y="362">不发声</text>

    <rect x="410" y="330" width="160" height="52" rx="12" fill="#fef3c7" stroke="#f59e0b" stroke-width="2"/>
    <text class="lab" x="428" y="362">过了 3.5 秒？</text>

    <rect x="410" y="420" width="160" height="52" rx="12" fill="#fff7ed" stroke="#f97316" stroke-width="2"/>
    <text class="lab" x="428" y="452">再喊小助手滚</text>

    <rect x="410" y="510" width="160" height="52" rx="12" fill="#fff7ed" stroke="#f97316" stroke-width="2"/>
    <text class="lab" x="428" y="542">HELLO 继续走</text>
  </g>

  <!-- 启动到循环 -->
  <path class="ar" d="M790 160 C790 194 125 190 125 226"/>
  <text class="small" x="360" y="190">准备好了，开始一遍遍检查</text>

  <!-- 循环内部 -->
  <path class="ar" d="M190 256 L236 256"/>
  <path class="ar" d="M360 256 L406 256"/>
  <path class="ar" d="M570 256 L626 256"/>

  <path class="ar" d="M760 256 L796 256"/>
  <text class="yes" x="770" y="248">是</text>
  <path class="ar" d="M865 282 L865 316"/>
  <path class="ar" d="M865 372 L865 406"/>

  <path class="ar" d="M695 292 L695 326"/>
  <text class="no" x="705" y="316">否</text>

  <path class="ar" d="M490 282 L490 326"/>
  <path class="ar" d="M490 382 L490 416"/>
  <text class="yes" x="500" y="407">是</text>
  <path class="ar" d="M490 472 L490 506"/>
  <path class="ar" d="M410 356 L375 356"/>
  <text class="no" x="380" y="348">否</text>

  <!-- 回到循环的汇流排 -->
  <path class="bus" d="M865 462 L865 600 L125 600"/>
  <path class="bus" d="M695 382 L695 600"/>
  <path class="bus" d="M490 562 L490 600"/>
  <path class="bus" d="M375 356 L375 600"/>
  <path class="blue" d="M125 600 L125 284"/>
  <text class="small" x="140" y="590">做完这一轮，回到“循环开始”</text>

  <!-- 底部说明 -->
  <rect x="600" y="520" width="330" height="96" rx="14" fill="#f8fafc" stroke="#cbd5e1"/>
  <text class="t note" x="620" y="550">大脑只做判断，不自己滚灯、不自己发声。</text>
  <text class="t note" x="620" y="578">小助手负责：滚点阵 + 播放声音卡片。</text>
  <text class="t note" x="620" y="604">所以两件事能一起做，互不耽误。</text>
</svg>

*图：程序在 Alpha Pi Zero 里的运行流程图（源文件：[code-run-flow.svg](code-run-flow.svg)）。*

照着图读一遍，就像跟着小人闯关：

1. **上电**：板子运行 `main.py`。
2. **先交代滚灯**：大脑喊一句“HELLO 开始滚”，就转身去管按钮了。
3. **进入循环**：每 100 毫秒问一次 A / B / C。
4. **有“刚按下”吗？** 有，就拿对应的声音卡片放给喇叭；没有，就跳过。
5. **到 3.5 秒了吗？** 到了，再喊小助手滚一圈；没到，就继续下一轮。
6. 不管刚才有没有按键、有没有滚灯，最后都 **回到循环开始**，所以它能一直工作。

注意看：滚灯和发音都发生在右边“小助手”那一侧，大脑只在中间做判断。
这就是它能一心二用的秘密。

---

## 八、第 3 课：给 Zero 刷上小智 AI

前两课里，板子照着我们写的小清单做事。还有另一种玩法：给它换一本“大书”——
**小智 AI 固件**。刷好以后，按住 **C 键**说话，它就能听、能答，
像对讲机里住了一个小伙伴。

> 这一课会动到板子的“大系统”，请一定要请大人一起操作。

**刷机前，先做两件准备**

> 如果运行命令时提示 `No module named esptool`，请大人用 conda 给它建一个独立的
> “小房间”（虚拟环境），不要装在 conda 的 base 房间里，更不要装进电脑的系统 Python：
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

   **道理**：这会把板子现在的全部内容拍一张“照片”存到电脑上。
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
   （仓库名沿用“STEM”，用的就是这块三键 Zero）。
2. 在网页里选串口 `/dev/cu.usbmodemAlphaPi2`，点开始刷入。
3. 等进度条慢慢走完，中间不要拔线。
4. 如果失败了，把 USB 线拔掉再插上，重新试一次。
   Zero **不用按 BOOT 键**。

**刷完试一试**

按住 **C 键**说话，松开后听听小智有没有回答。
这就是一块单片机板子最神奇的地方：同样的硬件，换一份程序，就变成了另一个“小伙伴”。

**想换回原来的程序怎么办？**

请大人执行：

```bash
python -m esptool --port /dev/cu.usbmodemAlphaPi2 --chip esp32c3 \
  write-flash 0x0 zero_backup.bin
```

**道理**：这是把刚才拍的“系统照片”贴回去，板子就回到刷机前的样子。

> 注意：小智 AI 这套固件是给 **Zero（三键、点阵板）** 用的。
> 另一块 One S（四键、彩屏）要用另外的 4in1 固件，不能混刷。

---

## 九、另一块板子 One S 能干什么？

Zero 只有小灯格，另一块 **Alpha Pi One S** 有一块真正的彩色屏幕，
可以玩“中国人民飞”这样的小游戏。

![One S 游戏开始画面](../images/01-initial-game.png)

*图：One S 的彩屏上，游戏刚开始的样子。*

![小燕子在后面追](../images/04-swallow-chase.png)

*图：一只小燕子追上来了，要赶紧躲开。*

![飞到 1000 米，创造纪录](../images/06-win-record.png)

*图：飞到终点 1000 米，屏幕上出现金色纪录。*

这些照片只是让你看看另一块板子长什么样、能玩什么。
本文主角仍然是三键的 Zero；两块板的键数、屏幕和固件都不一样，不要混用教程。

---

## 十、自己也来试一试

- 按一按 A、B、C，听听三张声音卡片有什么不同。
- 按 C 的时候数一数：是不是听到两遍“西”？（对，C 卡片本来就录了两遍。）
- 按住 A 不放：它会一直念吗？（答案：不会，因为只认"刚按下"那一下。）
- 盯着小灯数一数：HELLO 滚完一圈后，是不是又自己开始了？
- 想一想：如果要把 HELLO 换成你的名字，需要改哪张"格子图"？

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
  每 3.5 秒重触发一次异步滚动。`C.dat` 是把“西”读两遍、中间插 0.15 秒静音拼成的，
  所以按 C 会听到两次 C 的读音。
- 第 3 课刷机资料见 [`../EXPLORATION_2026.md`](../EXPLORATION_2026.md) 第 3 节；
  完整调试记录见同一文件。
