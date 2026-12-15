# One S 安全待机程序：什么都不做，只 sleep。
# 用途：板子因厂方 main.py 反复 initPy1() 假死时，用它替换 main.py，
#       让开机不再碰协处理器，从而恢复 REPL。恢复后再部署正常程序。
import time
while True:
    time.sleep_ms(1000)
