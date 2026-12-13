# -*- coding: utf-8 -*-
# 《中国人民飞》AlphaPi One S (ESP32-S2 / MicroPython) 板端版 v2
# 按键：A 左 / B 右 / C 上 / D 下；结束界面按 A 重来。
import time
import machine
import random
import gc
import st7789
from forNewPy1_241113 import *

# ---------------- 常量 ----------------
GOAL_M = 1000.0
PLAYER_SPEED = 30.0      # 爬升 米/秒
SWALLOW_SPEED = 29.0     # 燕子追击 米/秒
BEST_FILE = "best.txt"

initPy1()
W = tft.width()
H = tft.height()
HUD_H = 14

COL_BG = st7789.BLUE
COL_WHITE = st7789.WHITE
COL_RED = st7789.RED
COL_YEL = st7789.YELLOW
COL_BLACK = st7789.BLACK
COL_MAG = st7789.MAGENTA


# ---------------- 蜂鸣器（单次短鸣，保护不崩） ----------------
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


def death_tone():
    beep(220, 160)


def win_tone():
    for f in (523, 659, 784):
        beep(f, 120)
        time.sleep_ms(50)


# ---------------- 最佳记录 ----------------
def load_best():
    try:
        return float(open(BEST_FILE).read())
    except Exception:
        return 0.0


def save_best(v):
    try:
        open(BEST_FILE, "w").write(str(v))
    except Exception:
        pass


# ---------------- 状态 ----------------
def reset():
    return {
        "px": W // 2, "py": H - 24,
        "alt": 0.0, "t": 0.0,
        "obs": [], "swallow": None,
        "spawn": 0.0, "over": False, "win": False,
    }


def clamp(v, lo, hi):
    return lo if v < lo else hi if v > hi else v


def spawn_obstacle(s):
    x = random.randint(6, W - 20)
    kind = random.randint(0, 2)
    s["obs"].append({"x": x, "y": -10, "kind": kind, "w": 14, "h": 12})


def overlap(ax, ay, aw, ah, bx, by, bw, bh):
    return ax < bx + bw and ax + aw > bx and ay < by + bh and ay + ah > by


def update(s, dt):
    sp = 42.0 * dt
    if isPressed("A"):
        s["px"] -= sp
    if isPressed("B"):
        s["px"] += sp
    if isPressed("C"):
        s["py"] -= sp
    if isPressed("D"):
        s["py"] += sp
    s["px"] = clamp(s["px"], 6, W - 16)
    s["py"] = clamp(s["py"], HUD_H + 4, H - 16)

    s["alt"] += PLAYER_SPEED * dt
    s["t"] += dt

    s["spawn"] -= dt
    if s["spawn"] <= 0:
        spawn_obstacle(s)
        s["spawn"] = 1.4
    fall = 30.0 * dt
    for o in s["obs"]:
        o["y"] += fall
    s["obs"] = [o for o in s["obs"] if o["y"] < H + 10]

    if s["swallow"] is None:
        s["swallow"] = {"x": s["px"], "y": H + 10}
    sw = s["swallow"]
    sw["y"] -= SWALLOW_SPEED * dt * 0.6
    if sw["x"] < s["px"]:
        sw["x"] += 22.0 * dt
    elif sw["x"] > s["px"]:
        sw["x"] -= 22.0 * dt
    if sw["y"] < -10:
        s["swallow"] = None

    pw, ph = 10, 12
    for o in s["obs"]:
        if overlap(s["px"], s["py"], pw, ph, o["x"], o["y"], o["w"], o["h"]):
            s["over"] = True
            death_tone()
            return
    if s["swallow"]:
        if overlap(s["px"], s["py"], pw, ph, sw["x"] - 7, sw["y"] - 5, 14, 10):
            s["over"] = True
            death_tone()
            return

    if s["alt"] >= GOAL_M:
        s["over"] = True
        s["win"] = True
        best = load_best()
        if best == 0.0 or s["t"] < best:
            save_best(s["t"])
        win_tone()


# ---------------- 绘制 ----------------
def draw_scene(s):
    tft.fill(COL_BG)
    tft.fill_rect(0, 0, W, HUD_H, COL_BLACK)
    showStringWithXY(3, 3, "高度 %d/%d" % (int(s["alt"]), int(GOAL_M)))
    showStringWithXY(100, 3, "%.1fs" % s["t"])

    for o in s["obs"]:
        ox, oy = clamp(int(o["x"]), 0, W), clamp(int(o["y"]), -10, H)
        if o["kind"] == 0:
            tft.fill_circle(ox + 7, oy + 6, 6, COL_BLACK)
        elif o["kind"] == 1:
            tft.fill_rect(ox, oy, 14, 12, COL_RED)
        else:
            tft.fill_rect(ox, oy, 14, 10, COL_YEL)

    if s["swallow"]:
        sw = s["swallow"]
        tft.fill_circle(clamp(int(sw["x"]), 0, W), clamp(int(sw["y"]), -10, H), 5, COL_MAG)

    tft.fill_rect(clamp(int(s["px"]), 0, W), clamp(int(s["py"]), 0, H), 10, 12, COL_WHITE)


def draw_end(s, best):
    tft.fill(COL_BLACK)
    if s["win"]:
        showStringWithXY(18, 38, "抵达1000米!")
        showStringWithXY(18, 58, "用时 %.1fs" % s["t"])
        showStringWithXY(18, 78, "最佳 %.1fs" % best)
    else:
        showStringWithXY(28, 48, "撞死了")
        showStringWithXY(18, 70, "按A重来")


def main():
    best = load_best()
    s = reset()
    overlay = False
    a_was = False
    last = time.ticks_ms()

    while True:
        now = time.ticks_ms()
        dt = min((now - last) / 1000.0, 0.1)
        last = now

        if not s["over"]:
            update(s, dt)
            draw_scene(s)
            overlay = False
        else:
            if not overlay:
                draw_end(s, best)
                overlay = True
            a_down = bool(isPressed("A"))
            if a_down and not a_was:
                s = reset()
                best = load_best()
                overlay = False
            a_was = a_down

        gc.collect()
        time.sleep_ms(30)


main()
