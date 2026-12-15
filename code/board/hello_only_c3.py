# Alpha Pi Zero —— 最简单的入门程序：只让 5×5 点阵滚动 HELLO
# 不读按键、不放声音，适合第一次接触这块板子。
import time
import controlBoard as cb
from basic import DataStruct

# 把 "HELLO" 变成小灯能认识的一串信号
hello = DataStruct("HELLO").StringValue()

# 永远重复：请小助手滚一圈，等一圈快结束时再提醒一次
while True:
    cb.led_show_string_async(hello)
    time.sleep_ms(3500)
