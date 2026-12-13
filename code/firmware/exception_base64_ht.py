from ubinascii import b2a_base64
import time


def to_base64_exception(msg):
    msgBase64 = b2a_base64(msg).decode().strip()
    print("Base64ExceptionHT:")
    while len(msgBase64) > 60:
        time.sleep_ms(50)
        print(msgBase64[:60])
        msgBase64 = msgBase64[60:]
    time.sleep_ms(50)
    print(msgBase64)
    print("EndException")


