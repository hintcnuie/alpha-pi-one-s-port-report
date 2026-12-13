import protocol as p
import time
import machine
from machine import Pin, SPI
import st7789
import hal
machine.freq(240000000)
spi = SPI(2, baudrate=31250000, polarity=0, phase=0, sck=Pin(hal.gpio_map['tft_sck']), mosi=Pin(hal.gpio_map['tft_mosi']), miso=Pin(hal.gpio_map['tft_miso']))
tft = st7789.ST7789(spi, 128, 160, reset=Pin(hal.gpio_map['tft_rest'], Pin.OUT), cs=Pin(hal.gpio_map['tft_cs'], Pin.OUT), dc=Pin(hal.gpio_map['tft_dc'], Pin.OUT), backlight=Pin(hal.gpio_map['tft_bgl'], Pin.OUT), rotation=1)
tft.inversion_mode(False)
tft.init()
tft.fill(st7789.BLACK)
rev_len = p.uart_write(0x0f, bytearray([1]))
if rev_len != 1:
    time.sleep_ms(20)
    rev_len = p.uart_write(0x0f, bytearray([1]))
