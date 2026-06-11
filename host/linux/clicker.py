import argparse
import os
import sys

import serial
from serial.tools import list_ports

ARDUINO_VID = 0x2341
NANO_EVERY_PIDS = {0x0058, 0x8058}


def make_clicker():
    """Return a left_click() function. Prefer uinput (works on Wayland and X11),
    fall back to pynput (X11 only)."""
    try:
        from evdev import UInput, ecodes

        ui = UInput({ecodes.EV_KEY: [ecodes.BTN_LEFT]}, name="arduino-mouse-clicker")

        def left_click():
            ui.write(ecodes.EV_KEY, ecodes.BTN_LEFT, 1)
            ui.syn()
            ui.write(ecodes.EV_KEY, ecodes.BTN_LEFT, 0)
            ui.syn()

        print("Using evdev/uinput backend")
        return left_click
    except Exception as e:
        print(f"uinput unavailable ({e}), falling back to pynput")

    from pynput.mouse import Button, Controller

    mouse = Controller()

    def left_click():
        mouse.click(Button.left)

    if os.environ.get("XDG_SESSION_TYPE") == "wayland":
        print("WARNING: pynput on Wayland usually cannot inject clicks. "
              "Fix /dev/uinput permissions to use the uinput backend instead.")
    return left_click


def find_nano_every():
    matches = []
    for p in list_ports.comports():
        desc = (p.description or "") + " " + (p.product or "" if p.product else "")
        is_match = "nano every" in desc.lower()
        if not is_match and p.vid == ARDUINO_VID and p.pid in NANO_EVERY_PIDS:
            is_match = True
        if is_match:
            matches.append(p)
    return matches


def pick_port():
    ports = list(list_ports.comports())
    if not ports:
        sys.exit("No serial ports found. Plug in the Arduino.")
    print("Available ports:")
    for i, p in enumerate(ports):
        print(f"  [{i}] {p.device}  {p.description}")
    choice = input("Pick a port number: ").strip()
    return ports[int(choice)].device


def resolve_port(explicit):
    if explicit:
        return explicit
    matches = find_nano_every()
    if len(matches) == 1:
        print(f"Auto-detected Nano Every on {matches[0].device}")
        return matches[0].device
    if len(matches) > 1:
        print("Multiple Nano Every boards found:")
        for i, p in enumerate(matches):
            print(f"  [{i}] {p.device}  {p.description}")
        choice = input("Pick one: ").strip()
        return matches[int(choice)].device
    print("No Nano Every auto-detected — falling back to manual list.")
    return pick_port()


def main():
    parser = argparse.ArgumentParser(description="Arduino serial -> mouse click (Linux)")
    parser.add_argument("--port", help="e.g. /dev/ttyACM0")
    parser.add_argument("--baud", type=int, default=115200)
    args = parser.parse_args()

    left_click = make_clicker()
    port = resolve_port(args.port)

    with serial.Serial(port, args.baud, timeout=None) as ser:
        print(f"Listening on {port} @ {args.baud}. Ctrl+C to quit.", flush=True)
        while True:
            b = ser.read(1)
            if b == b".":
                continue  # heartbeat — keeps USB pipe flushing
            if b == b"C":
                try:
                    left_click()
                    print("click", flush=True)
                except Exception as e:
                    print(f"ERROR: {type(e).__name__}: {e}", flush=True)
            else:
                print(f"recv: {b!r}", flush=True)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
