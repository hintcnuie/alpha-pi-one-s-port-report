# Alpha Pi Zero —— 第 3 课：红外"眼睛" + RGB"彩灯"
# 接线：P1 接红外模块（GPIO 5），P2 接 RGB 彩灯板（GPIO 4）
# 玩法：有人在红外模块前走动/挥手 -> 14 颗彩灯亮起彩虹；人走开 -> 彩灯熄灭。
import time
import sensor
import actuator
from basic import DataStruct

IR_PIN = "5"     # P1 口：红外模块
RGB_PIN = "4"    # P2 口：RGB 彩灯板（14 颗灯）

actuator.InitNP(DataStruct(RGB_PIN))        # 告诉大脑：P2 口上有一串彩灯
actuator.SetBrightness(DataStruct("60"))    # 亮度 0～100


def clear():
    # 把 14 颗灯全部熄灭（编号 0～13，对应板上的 1～14 号）
    for i in range(14):
        actuator.setPixelColor(DataStruct(str(i)), DataStruct(0))


clear()        # 开机先把灯全部关掉
was = 0        # 上一次看到的状态：0=没人

while True:
    cur = sensor.read_infrared_sensor(DataStruct(IR_PIN))  # 0=没人，1=有人
    if cur == 1 and was == 0:     # 刚刚有人来
        actuator.ShowRainbow()    # 亮起彩虹
    elif cur == 0 and was == 1:   # 刚刚人走了
        clear()                   # 全部熄灭
    was = cur
    time.sleep_ms(100)            # 歇 0.1 秒，再看一次
