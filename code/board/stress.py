# 临时压力测试：重复 死亡蜂鸣 -> 结束画面 -> 重开画面
from forNewPy1_241113 import *
import st7789, machine, time, gc

initPy1()
W = tft.width()
H = tft.height()


def beep(freq, ms):
    p = None
    try:
        p = machine.PWM(machine.Pin(21), freq=freq, duty=300)
        time.sleep_ms(ms)
    except Exception:
        pass
    finally:
        if p is not None:
            try:
                p.deinit()
            except Exception:
                pass


for cycle in range(8):
    # 死亡蜂鸣
    beep(220, 120)
    # 结束画面
    tft.fill(st7789.BLACK)
    showStringWithXY(28, 48, "撞死了")
    showStringWithXY(18, 70, "按A重来")
    time.sleep_ms(60)
    # 重开画面
    tft.fill(st7789.BLUE)
    tft.fill_rect(0, 0, W, 14, st7789.BLACK)
    showStringWithXY(3, 3, "高度 15/1000")
    showStringWithXY(100, 3, "0.5s")
    tft.fill_rect(W // 2, H - 24, 10, 12, st7789.WHITE)
    tft.fill_circle(30, 60, 5, st7789.MAGENTA)
    gc.collect()

raise Exception("stress 8 cycles ok")
