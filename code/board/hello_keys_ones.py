# Alpha Pi One S 第 2 课：彩屏显示 HELLO + 四个按键发出声音
# 按 A / B / C / D，屏幕显示对应字母并换颜色，喇叭播放一段内置音乐。
# 按键读取用厂方 key1..4 的 GPIO 电平（实测最稳），松开后回到 HELLO。
# 实测证据：见 EXPLORATION_ONE_S_V18.md 的按键闭环记录。

from forNewPy1_241113 import *   # 厂方工具箱：tft / key1..4 / playMusic / showStringWithXY
initPy1()                        # 开机第一步：叫醒屏幕和协处理器（只调用一次）

# 四个按键：厂方 Pin 对象 + 对应字母 + 背景颜色（RGB565）
KEYS = [
    (key1, "A", 0xF800),   # 红
    (key2, "B", 0x07E0),   # 绿
    (key3, "C", 0x001F),   # 蓝
    (key4, "D", 0xFFE0),   # 黄
]

def show_hello():
    tft.fill(0x0000FF)                  # 蓝底
    showStringWithXY(55, 55, "HELLO")   # 中间写 HELLO

show_hello()                            # 开机先显示 HELLO

prev = [0, 0, 0, 0]                     # 上一刻每个键的状态
while True:
    for i, (pin, ch, color) in enumerate(KEYS):
        cur = pin.value()               # 直读 GPIO：没按=0，按下=1
        if cur == 1 and prev[i] == 0:   # 只看“刚按下”那一下（上升沿）
            tft.fill(color)
            showStringWithXY(70, 55, ch)    # 屏幕显示按下的字母
            playMusic(2)                    # 唱歌（板内自带音乐）
            time.sleep_ms(600)              # 让画面和声音留久一点
            show_hello()                    # 回到 HELLO
        prev[i] = cur
    time.sleep_ms(50)                   # 20Hz 轮询
