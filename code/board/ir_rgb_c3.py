# Alpha Pi Zero —— 第 3 课 第 3 步（最终效果）：有人来 → Welcome + 说话 + 彩灯闪烁
# 接线：P1 接红外模块（GPIO 5），P2 接 RGB 彩灯板（GPIO 4）
# 声音卡片 welcome.dat：用 tools/make_voice.py 把"你好呀，欢迎欢迎"做成的板载 WAV
# 玩法：红外看到人（从 0 跳到 1）的那一下，屏幕滚 Welcome、喇叭说欢迎、彩灯闪 8 下。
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
    last = time.ticks_ms()                     #    记住上一次换灯的时刻
    on = False
    i = 0
    while i < 2000:                           # ③ 声音说多久，彩灯就闪多久
        try:
            next(loop)                        # 全速送出一小段声音（千万不能在这儿睡）
        except StopIteration:                 # 声音送完了，停下来
            break
        now = time.ticks_ms()
        if time.ticks_diff(now, last) >= 180: # 到点才换灯，不挡住心跳
            last = now
            on = not on
            if on:
                actuator.ShowRainbow()         # 亮：一整圈彩虹
            else:
                clear()                        # 灭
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
