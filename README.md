# Arduino-mouse-clicker

This is an Arduino EVERY mouse clicker for the robot arm. This way the robot can click on to Windows and control my Ender 3 pnp mashine. It will repeat the PCB assembly for the RGB board.

Press a physical switch → your PC performs a left mouse click.

The Arduino firmware is the same for every OS — it just sends a byte over USB serial on each press. Only the host program that turns that byte into a mouse click is OS-specific, so pick your folder:

- **`host/windows/`** — clicks via the Windows SendInput API
- **`host/linux/`** — clicks via the kernel uinput interface (works on both Wayland and X11)

## Wiring

Connect the switch between Arduino pin **D2** and **GND**. That's it.

## 1. Flash the Arduino

Open this repo in **VS Code with the PlatformIO extension**, plug in the Nano Every, click **Upload**. Or from a terminal: `pio run -t upload`. Done. (Only needed once per board — the same firmware works no matter which OS the board is later plugged into.)

## 2a. Run on Windows

Copy the `host/windows/` folder to your Windows PC, plug in the Arduino, then:

- **`run.bat`** — double-click to run with a console window (shows `click` for each press; good for testing).
- **`run-silent.vbs`** — double-click to run hidden, no console window. Drop a copy in your Startup folder (`Win+R` → `shell:startup`) to auto-launch at login.

The first run installs Python and the needed packages automatically (~1 min, internet required, accept any SmartScreen prompt). Every run after that is instant.

## 2b. Run on Linux

Plug in the Arduino, then:

```bash
host/linux/run.sh
```

The first run creates a virtualenv and installs the needed packages automatically (internet required). Every run after that is instant.

Two permissions are needed (most desktop distros already have the first):

- **Serial port** — your user must be in the `dialout` group: `sudo usermod -aG dialout $USER` (log out and back in).
- **`/dev/uinput`** — needed to inject clicks. Either run once with `sudo`, or grant your user access permanently:

  ```bash
  echo 'KERNEL=="uinput", MODE="0660", TAG+="uaccess"' | sudo tee /etc/udev/rules.d/99-uinput.rules
  sudo udevadm control --reload-rules && sudo udevadm trigger
  ```

To auto-launch at login, add `host/linux/run.sh` as a startup application in your desktop's settings (e.g. GNOME Tweaks → Startup Applications).

## Troubleshooting

| Problem | Fix |
|---|---|
| Clicks feel laggy or get stuck for a few seconds | Unplug the Arduino, plug it back in, then start the host program again. |
| `Could not open port 'COMx'` / `/dev/ttyACM0` busy | Close VS Code's Serial Monitor — it's holding the port. |
| Nothing happens on press | Check wiring (D2 ↔ switch ↔ GND) and that the firmware uploaded. The onboard LED should blink on each press. |
| SmartScreen blocks `run.bat` (Windows) | Click **More info** → **Run anyway**. First run only. |
| `Permission denied` on `/dev/ttyACM0` (Linux) | Add yourself to the `dialout` group — see **2b** above. |
| `uinput unavailable` warning (Linux) | Fix `/dev/uinput` permissions — see **2b** above. On Wayland the pynput fallback cannot click. |
| Click happens twice per press | Increase `LOCKOUT_MS` in `src/main.cpp`, re-upload. |
