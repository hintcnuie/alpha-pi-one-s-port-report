# AlphaPi One S 板上自检：屏幕填色 + 四按键读取 + 蜂鸣器
# 移植自 macOS 版《中国人民飞》，先确认硬件方向，再上完整游戏。
import time
import machine
import st7789
from forNewPy1_241113 import *

# 初始化屏幕（板载自带封装，保证分辨率/旋转/颜色顺序正确）
initPy1()
W = tft.width()
H = tft.height()
try:
    tft.on()
except Exception:
    pass

BUZZER_PIN = 21  # hal.gpio_map['buzzer']


def beep(freq, ms):
    """蜂鸣器短鸣，freq 频率 Hz，ms 时长毫秒。"""
    p = machine.PWM(machine.Pin(BUZZER_PIN), freq=freq, duty=512)
    time.sleep_ms(ms)
    p.deinit()


# 1) 四色循环，验证背光/颜色顺序/刷新
for c in (st7789.RED, st7789.GREEN, st7789.BLUE, st7789.WHITE):
    tft.fill(c)
    time.sleep_ms(450)

# 2) 画边框 + 标题 + 分辨率
tft.fill(st7789.BLACK)
tft.rect(2, 2, W - 4, H - 4, st7789.WHITE)
tft.text("AlphaPi ONES", 8, 8, st7789.WHITE)
tft.text("W%dx%d" % (W, H), 8, 24, st7789.YELLOW)
tft.text("press A B C D", 8, 40, st7789.CYAN)

# 3) 轮询四键：按下瞬间蜂鸣并在中央显示键名
LABELS = ["A", "B", "C", "D"]
last = [False, False, False, False]
while True:
    for i, lab in enumerate(LABELS):
        pressed = isPressed(lab)
        if pressed and not last[i]:
            beep(880, 120)
            tft.fill_rect(0, 70, W, 40, st7789.BLACK)
            tft.text("KEY " + lab, 40, 84, st7789.CYAN)
        last[i] = pressed
    time.sleep_ms(30)
