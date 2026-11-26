"""Check that the three status LEDs on the breadboard can be driven from the Raspberry Pi GPIO.

Test only: this script is not part of the app. Pin numbers are BCM (GPIO) numbers.

Default wiring (anode side through a resistor, cathodes to a common GND on physical pin 9):
    green = GPIO17 (physical 11)
    blue  = GPIO27 (physical 13)
    red   = GPIO22 (physical 15)
GPIO3 (physical 5) is used by the power button and is refused.

Steps:
    1. Light each LED alone for --on-time seconds and print which pin it is on.
    2. Blink each LED in turn, --blinks times with a --blink-period second period.
    3. Turn all three on together for --on-time seconds, then off.
Steps 1-3 are repeated --repeat times. On exit (including Ctrl+C) all LEDs are turned off
and the GPIO pins are released.

Requirements: gpiozero. Raspberry Pi OS ships it for the system Python 3, so run this script
with the system interpreter (/usr/bin/python3), not the app venv (~/venv), which may not see it.
Check with:
    /usr/bin/python3 -c "import gpiozero; print(gpiozero.__version__)"

Example:
    /usr/bin/python3 ~/led_blink_test.py
    /usr/bin/python3 ~/led_blink_test.py --green 17 --blue 27 --red 22 --repeat 3 --blinks 10
"""

import argparse
import sys
import time

RESERVED_PINS = {3: "power button"}


def parse_args():
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--green", type=int, default=17, help="BCM pin of the green LED")
    parser.add_argument("--blue", type=int, default=27, help="BCM pin of the blue LED")
    parser.add_argument("--red", type=int, default=22, help="BCM pin of the red LED")
    parser.add_argument("--repeat", type=int, default=1, help="How many times to run steps 1-3")
    parser.add_argument("--blinks", type=int, default=5, help="Step 2: blinks per LED")
    parser.add_argument("--blink-period", type=float, default=0.5, help="Step 2: seconds per on/off cycle")
    parser.add_argument("--on-time", type=float, default=1.0, help="Steps 1 and 3: seconds an LED stays on")
    args = parser.parse_args()

    pins = {"green": args.green, "blue": args.blue, "red": args.red}
    for name, pin in pins.items():
        if pin in RESERVED_PINS:
            parser.error(f"--{name} {pin}: GPIO{pin} is used by the {RESERVED_PINS[pin]}")
    if len(set(pins.values())) != len(pins):
        parser.error(f"each LED needs its own pin, got {pins}")
    if args.repeat < 1 or args.blinks < 1:
        parser.error("--repeat and --blinks must be at least 1")
    if args.blink_period <= 0 or args.on_time <= 0:
        parser.error("--blink-period and --on-time must be positive")
    return args, pins


def main():
    args, pins = parse_args()

    try:
        from gpiozero import LED
    except ImportError:
        sys.exit("gpiozero not found. Run with /usr/bin/python3 (see --help).")

    leds = {}
    try:
        for name, pin in pins.items():
            leds[name] = LED(pin)

        for round_index in range(1, args.repeat + 1):
            print(f"--- round {round_index}/{args.repeat} ---")

            print("step 1: one LED at a time")
            for name, led in leds.items():
                print(f"  {name:5s} on  (GPIO{pins[name]})")
                led.on()
                time.sleep(args.on_time)
                led.off()

            print(f"step 2: blink each LED {args.blinks} times ({args.blink_period}s period)")
            half = args.blink_period / 2
            for name, led in leds.items():
                print(f"  {name:5s} blinking (GPIO{pins[name]})")
                for _ in range(args.blinks):
                    led.on()
                    time.sleep(half)
                    led.off()
                    time.sleep(half)

            print("step 3: all on")
            for led in leds.values():
                led.on()
            time.sleep(args.on_time)
            print("step 3: all off")
            for led in leds.values():
                led.off()
            time.sleep(args.on_time)

        print("done")
    except KeyboardInterrupt:
        print("\nstopped")
    finally:
        for led in leds.values():
            led.off()
            led.close()


if __name__ == "__main__":
    main()
