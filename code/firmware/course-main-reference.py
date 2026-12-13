import sys
import uio
import exception_base64_ht


exception_buf = uio.StringIO()
try:

    from forNewPy1_241113 import *
    clear_s = clear
    def clear():
        time.sleep(0.2)
        clear_s()
    initPy1()
    sleep = time.sleep
    lightOff_s = lightOff
    def lightOff(num1, num2):
        if num1 > num2:
            return
        if num1 > 10:
            num1 = 10
        if  num2 > 10:
            num2 = 10
        lightOff_s(num1, num2)
    isLightInit=0
    lightOn_s = lightOn
    def lightOn(color='白',start=1,end=10,num=1,rgb_num=0):
        global isLightInit
        if isLightInit==0:
            isLightInit = 1
            initLight(10)
        lightOn_s(color, start, end, num, rgb_num)
    setVolume(6)
    while True:


        v = getVolume()
        printPos(v, "中间")
        clear()
        lightOn("红", 1, v)
        lightOff(v + 1, 10)
        if isPressed("A"):
            playMusic(2)



except Exception as e:
    sys.print_exception(e, exception_buf)
    exception_str = exception_buf.getvalue()
    exception_base64_ht.to_base64_exception(exception_str)
