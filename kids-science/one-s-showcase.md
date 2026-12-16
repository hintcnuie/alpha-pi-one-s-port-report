# 另一块板子：Alpha Pi One S 能玩什么？

> 这是一篇"顺带看看"的小短文，主角不是它。
> 想学从零开发那块三键板子，请回到 [`zero-for-beginners.md`](zero-for-beginners.md)。

先说清楚：本文这块 **Alpha Pi One S** 和入门科普里那块 **Alpha Pi Zero** 是**两块不同的板子**。

| | Alpha Pi Zero（科普文主角） | Alpha Pi One S（本文） |
| --- | --- | --- |
| 按键 | 三个：A / B / C | 四个：A / B / C / D |
| 屏幕 | 5×5 小灯格（只能滚字） | 真正的彩色屏幕（160×128） |
| 主控 | ESP32-C3 | ESP32-S2 |
| 按键通路 | 按键直连主控 | 按键由协处理器扫描 |

![Alpha Pi One S 板子照片](../images/07-alphapi-one-s.jpg)

*图：Alpha Pi One S——四键、彩屏、带红外小窗。*

## 它能玩什么？

因为有彩色屏幕，One S 可以玩真正的画面小游戏，比如"中国人民飞"：
你控制一架小飞机往前飞，后面有小燕子追上来，飞到终点还能刷新纪录。

![One S 游戏开始画面](../images/01-initial-game.png)

*图：彩屏上，游戏刚开始的样子。*

![小燕子在后面追](../images/04-swallow-chase.png)

*图：一只小燕子追上来了，要赶紧躲开。*

![飞到 1000 米，创造纪录](../images/06-win-record.png)

*图：飞到终点 1000 米，屏幕上出现金色纪录。*

## 一块小板子的两种活法

这两块板子最神奇的地方是：**同样的"Alpha Pi"名字，换一份程序就变成另一个玩具。**

- Zero 装上我们写的清单 → 会滚 HELLO、按键念字母；
- Zero 刷上小智 AI → 按住 C 键就能对话（见科普文第 4 课）；
- One S 刷上 4in1 固件 → 能玩四个小游戏、听网络收音机。

不过要记住：**固件不能混刷**。One S 的 4in1 固件需要 2MB 内存（PSRAM），
Zero 没有这颗内存，刷不进去；反过来 Zero 的小智固件也不是给 One S 用的。

想了解 Zero 是怎么从零开发的，回到 [`zero-for-beginners.md`](zero-for-beginners.md) 从头读起。
更完整的技术对比见 [`../README.md`](../README.md)。
