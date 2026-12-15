# Alpha Pi Mini 巡线小车模板（引脚待实测，不要直接上板运行）
#
# 重要：
# 1. Mini 的电机/传感器 GPIO 尚未实测，下面所有引脚都是占位符。
# 2. ENABLE_MOTORS 默认为 False。只有在架空小车、确认引脚和转向后，才能改成 True。
# 3. 本模板只用标准 machine.Pin / machine.PWM，不假设存在厂方私有模块。
#
# 用法：先用 code/host/probe_mini_safe.py 探测模块与 GPIO；
#       再把 MOTOR_PINS / SENSOR_PINS / BUTTON_PINS 改成实测值。

from machine import Pin, PWM
from time import sleep_ms

ENABLE_MOTORS = False   # 安全开关：确认引脚前保持 False

# ---- 待实测区：把下面的数字换成 Mini 的真实 GPIO ----
PIN_LEFT_IN1 = -1
PIN_LEFT_IN2 = -1
PIN_RIGHT_IN1 = -1
PIN_RIGHT_IN2 = -1
PIN_LEFT_SENSOR = -1
PIN_RIGHT_SENSOR = -1
PIN_BUTTON_A = -1
PIN_BUTTON_B = -1

# 反射式传感器：黑线=1 还是黑线=0，需要现场读数确认。
BLACK_IS_HIGH = True

PWM_FREQ = 1000
BASE_DUTY = 400        # 0..1023，先用小占空比
TURN_DUTY = 650


def require_pins():
    pins = (PIN_LEFT_IN1, PIN_LEFT_IN2, PIN_RIGHT_IN1, PIN_RIGHT_IN2,
            PIN_LEFT_SENSOR, PIN_RIGHT_SENSOR, PIN_BUTTON_A, PIN_BUTTON_B)
    if any(p < 0 for p in pins):
        raise ValueError("请先把待实测区的 GPIO 数字改成真实引脚")


class Motor:
    def __init__(self, in1, in2):
        self.a = PWM(Pin(in1), freq=PWM_FREQ)
        self.b = PWM(Pin(in2), freq=PWM_FREQ)

    def stop(self):
        self.a.duty(0)
        self.b.duty(0)

    def forward(self, duty):
        self.a.duty(duty)
        self.b.duty(0)

    def backward(self, duty):
        self.a.duty(0)
        self.b.duty(duty)


def is_black(pin):
    return bool(pin.value()) == BLACK_IS_HIGH


def main():
    require_pins()

    left = Motor(PIN_LEFT_IN1, PIN_LEFT_IN2)
    right = Motor(PIN_RIGHT_IN1, PIN_RIGHT_IN2)
    ls = Pin(PIN_LEFT_SENSOR, Pin.IN, Pin.PULL_UP)
    rs = Pin(PIN_RIGHT_SENSOR, Pin.IN, Pin.PULL_UP)
    key_a = Pin(PIN_BUTTON_A, Pin.IN, Pin.PULL_UP)
    key_b = Pin(PIN_BUTTON_B, Pin.IN, Pin.PULL_UP)

    print("Mini line follower template ready. ENABLE_MOTORS =", ENABLE_MOTORS)

    while True:
        l_black = is_black(ls)
        r_black = is_black(rs)

        if not ENABLE_MOTORS:
            print("sensor:", l_black, r_black,
                  "keys:", key_a.value(), key_b.value())
            sleep_ms(200)
            continue

        if l_black and r_black:
            # 两条黑线：简单策略是停车，避免冲出赛道。
            left.stop(); right.stop()
        elif l_black:
            # 左眼看到黑线：向左修正（转向方向要实车验证）。
            left.backward(TURN_DUTY // 2)
            right.forward(TURN_DUTY)
        elif r_black:
            right.backward(TURN_DUTY // 2)
            left.forward(TURN_DUTY)
        else:
            left.forward(BASE_DUTY)
            right.forward(BASE_DUTY)

        sleep_ms(20)


if __name__ == "__main__":
    main()
