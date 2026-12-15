# AlphaPi C3 —— 点阵持续滚动 HELLO + A/B/C 按键发音
# 音频：本地 TTS Gateway (news_f 新闻女声)，板载私有格式 22050Hz/mono/8bit-unsigned PCM
#   fmt chunk=18, data@44, 无 LIST chunk（同 hello.dat）；C 读两遍，整体增益 1.82x
# 按键：直读 controlBoard.keys[k].value() 上升沿检测，不调 Update()（避开协处理器卡死坑）
# 显示：led_show_string_async 异步滚动，主循环周期性重触发实现无限循环，不阻塞按键
import time
import controlBoard as cb
from basic import DataStruct

# ---------- 1) 点阵持续滚动 HELLO ----------
# showString() 是同步阻塞版（一圈约 3.7s）；led_show_string_async() 是异步版，
# 调用后立即返回、由协处理器滚一圈（showIndex+1），滚完停下。
# 策略：异步启动 + 主循环每 SCROLL_MS 重触发一次 => HELLO 一直滚，且按键检测不被阻塞。
SCROLL_MS = 3500          # 小于一圈时长(~3.7s)，略微重叠保证无缝
hello_data = DataStruct("HELLO").StringValue()

def start_scroll():
    try:
        cb.led_show_string_async(hello_data)
    except Exception as e:
        print("scroll err:", repr(e))

start_scroll()
last_scroll = time.ticks_ms()

# ---------- 2) 按键 -> 发音 ----------
KEY_FILE = {"A": "A.dat", "B": "B.dat", "C": "C.dat"}
KEYS = [("A", cb.keys["A"]), ("B", cb.keys["B"]), ("C", cb.keys["C"])]

def say(name):
    fn = KEY_FILE.get(name)
    if not fn:
        return
    try:
        cb.stopPlay()
    except Exception:
        pass
    try:
        cb.play(fn)            # 同步播放，返回即播完
    except Exception as e:
        print("play err:", repr(e))

def read_raw():
    """直读 GPIO 电平：按下=1，松开=0。不碰协处理器，最安全。"""
    return tuple(1 if p.value() else 0 for _, p in KEYS)

prev = read_raw()
print("HELLO keys ready (infinite scroll), baseline=", prev)

# 主循环：10Hz 轮询按键；周期性重触发 HELLO 滚动。全程不调 Update()。
while True:
    time.sleep_ms(100)
    cur = read_raw()
    for i, (name, _) in enumerate(KEYS):
        if cur[i] == 1 and prev[i] == 0:      # 上升沿 = 按下
            print("KEY", name, "pressed ->", KEY_FILE[name])
            say(name)
    prev = cur
    # HELLO 持续滚动：每隔 SCROLL_MS 重新异步启动一次
    now = time.ticks_ms()
    if time.ticks_diff(now, last_scroll) >= SCROLL_MS:
        start_scroll()
        last_scroll = now
