# Alpha Pi One S 第 2 课：彩屏显示 HELLO + 四个按键发出声音
# 按 A / B / C / D，屏幕显示对应字母，喇叭播放一段内置音乐。
# 开机后一直滚 HELLO 的"静态大字版"（彩屏不需要像点阵那样滚）。

from forNewPy1_241113 import *   # 厂方工具箱：tft / isPressed / playMusic / showStringWithXY
initPy1()                        # 开机第一步：叫醒屏幕和协处理器

# 四个按键对应的（屏幕文字, 背景颜色）。颜色是 RGB565 数字。
KEYS = {
    "A": ("A", 0xF800),   # 红
    "B": ("B", 0x07E0),   # 绿
    "C": ("C", 0x001F),   # 蓝
    "D": ("D", 0xFFE0),   # 黄
}

def show_hello():
    tft.fill(0x0000FF)                 # 蓝底
    showStringWithXY(55, 55, "HELLO")  # 中间写 HELLO

show_hello()                            # 开机先显示 HELLO

while True:
    for ch in "ABCD":
        if isPressed(ch):               # 厂方封装：按键被按下返回 True
            text, color = KEYS[ch]
            tft.fill(color)
            showStringWithXY(70, 55, text)   # 屏幕显示按下的字母
            playMusic(2)                     # 播放一段内置音乐（喇叭）
            time.sleep_ms(600)               # 等一会儿，让声音和画面留久一点
            show_hello()                     # 回到 HELLO
    time.sleep_ms(100)                  # 10Hz 轮询，别问太快
