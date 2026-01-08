import time

import board
import displayio
import neopixel
import terminalio
from adafruit_display_text import label
from adafruit_ticks import ticks_ms, ticks_add, ticks_less
from adafruit_debouncer import Debouncer

from adafruit_pybadger import pybadger

MAX_LED = 1
MIN_LED = 0.01

RED = (255, 0, 0)
ORANGE = (153, 51, 0)
YELLOW = (153, 102, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
PURPLE = (102, 0, 204)
VIOLET = (153, 0, 153)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
colors = [RED, ORANGE, YELLOW, GREEN, BLUE, PURPLE, VIOLET, WHITE, BLACK]

NEOPIXEL_COUNT = 5

def main():
    print(f'Starting up: {ticks_ms()}')

    led_brightness = 0.1
    neopixel_wait_time = 500

    tones = (524, 660, 784, 1046)

    pybadger.pixels.deinit()
    pixels = neopixel.NeoPixel(board.NEOPIXEL, NEOPIXEL_COUNT, brightness=led_brightness)
    for i in range(NEOPIXEL_COUNT):
        pixels[i] = colors[i]

    start = Debouncer(lambda: pybadger.button.start)
    select = Debouncer(lambda: pybadger.button.select)

    up = Debouncer(lambda: pybadger.button.up)
    right = Debouncer(lambda: pybadger.button.right)
    down = Debouncer(lambda: pybadger.button.down)
    left = Debouncer(lambda: pybadger.button.left)

    b = Debouncer(lambda: pybadger.button.b)
    a = Debouncer(lambda: pybadger.button.a)


    display = board.DISPLAY

    print(f'Setting up display: {ticks_ms()}')
    # main group to hold everything
    main_group = displayio.Group()

    # white background. Scaled to save RAM
    bg_bitmap = displayio.Bitmap(display.width // 8, display.height // 8, 1)
    bg_palette = displayio.Palette(1)
    bg_palette[0] = 0xFFFFFF
    bg_sprite = displayio.TileGrid(bg_bitmap, x=0, y=0, pixel_shader=bg_palette)
    bg_group = displayio.Group(scale=8)
    bg_group.append(bg_sprite)
    main_group.append(bg_group)

    another_text = label.Label(
        terminalio.FONT,
        scale=1,
        text="Hello, World!",
        color=0x000000,
    )
    # centered
    another_text.anchor_point = (0.5, 0.5)
    another_text.anchored_position = (display.width // 2, display.height // 2)
    main_group.append(another_text)

    # show the main group and refresh.
    display.root_group = main_group
    display.refresh()

    should_rotate = True

    print(f'Running: {ticks_ms()}')
    deadline = ticks_add(ticks_ms(), neopixel_wait_time)
    l2r = False
    while True:
        if should_rotate:
            if not ticks_less(ticks_ms(), deadline):
                rotate(pixels, l2r)
                deadline = ticks_add(ticks_ms(), neopixel_wait_time)


        start.update()
        select.update()
        up.update()
        down.update()
        left.update()
        right.update()
        b.update()
        a.update()

        if start.fell:
            if should_rotate:
                print("STOP  LED animation")
                should_rotate = False
            else:
                print("START LED animation")
                should_rotate = True

        if pybadger.button.right:
            l2r = True
        if pybadger.button.left:
            l2r = False

        update_brightness = False
        if up.fell:
            if led_brightness >= MAX_LED:
                led_brightness = MAX_LED
                print(f'Brightness already MAX')
            else:
                led_brightness += 0.05
                print(f'Brightness UP: {led_brightness}')
                update_brightness = True
        if down.fell:
            if led_brightness <= MIN_LED:
                led_brightness = MIN_LED
                print(f'Brightness already MIN')
            else:
                led_brightness -= 0.05
                print(f'Brightness DOWN: {led_brightness}')
                update_brightness = True
        if a.fell:
            if led_brightness < MAX_LED:
                led_brightness = 1.0
                update_brightness = True
                print(f'Brightness to MAX')
            else:
                print(f'Brightness already MAX')
        if b.fell:
            if led_brightness > MIN_LED:
                led_brightness = 0.01
                update_brightness = True
                print(f'Brightness to MIN')
            else:
                print(f'Brightness already MIN')

        if update_brightness:
            pixels.deinit()
            pixels = neopixel.NeoPixel(board.NEOPIXEL, NEOPIXEL_COUNT, brightness=led_brightness)

        time.sleep(0.001)

def rotate(pixels, l2r=True):
    global colors
    if l2r:
        x = len(colors) -1
    else:
        x = -(len(colors) - 1)
    colors = colors[x:] + colors[:x]
    for i in range(NEOPIXEL_COUNT):
        pixels[i] = colors[i]


if __name__ == "__main__":
     main()
