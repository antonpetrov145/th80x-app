# EPOMAKER TH80 X control (Linux)

A small local web app for the parts of the Epomaker TH80 X that Epomaker's Windows/macOS software
normally handles. Right now it sets the **screen clock**. Since its chrome app doesn't work for me.

## Run

```sh
cd ~/epomaker-th80x
uv run app.py
```

The app opens http://127.0.0.1:5080 in your browser (any browser). Click **Set keyboard clock**.
You can also start it from the app menu: **TH80 X Control**.
Stop the server with `Ctrl+C`; closing the browser tab does not stop it.

Command line, without the web app:

```sh
th80x-settime            # symlink to keyboard.py
```

Tests (no keyboard needed): `uv run python -m unittest`

## Requirements

- Keyboard connected **with the USB cable** (USB ID `3151:4015`). The 2.4 GHz dongle and Bluetooth have
  different USB IDs and aren't supported yet.
- Your user can read and write the keyboard's `/dev/hidraw*` devices. Already set up on this machine by
  `/etc/udev/rules.d/70-epomaker-all.rules` (from Epomaker) and `99-hidraw.rules`. On a new machine:

  ```sh
  echo 'SUBSYSTEM=="hidraw", ATTRS{idVendor}=="3151", ATTRS{idProduct}=="4015", TAG+="uaccess"' \
    | sudo tee /etc/udev/rules.d/70-th80x.rules
  sudo udevadm control --reload && sudo udevadm trigger
  ```

## How it works

| File | What it does |
|------|--------------|
| `keyboard.py` | Finds the keyboard and sends it commands. Standard library only, no Flask. |
| `app.py` | Flask server: the page at `/` and the JSON API under `/api/`. |
| `templates/index.html` | The page. Calls the API with `fetch`. |
| `test_keyboard.py` | Checks the packet layout and the API, without a keyboard. |

The keyboard shows up as three HID interfaces (`/dev/hidraw*`): normal keys, media keys, and a
vendor interface (usage page `0xFFFF`) with a 64-byte feature report. Every setting goes through that
vendor interface: `keyboard.send_feature(packet)` sends one 64-byte packet with the `HIDIOCSFEATURE` ioctl.

Clock packet (64 bytes, zero-padded):

```
28 00 00 00 00 00 00 d7  YY YY  MM  DD  hh  mm  ss
│                    │   └ year, 2 bytes big-endian; then month, day, hour, minute, second (binary)
│                    └ checksum: 0xFF - sum(bytes 0..6)
└ command 0x28 = set time
```

Source of this format: [strodgers/epomaker-controller](https://github.com/strodgers/epomaker-controller)
(`EpomakerTimeCommand.py`, `Report.py`), which lists `3151:4015` as supported. It isn't documented by Epomaker.

## Adding a feature

1. In `keyboard.py`, add a function that builds the 64-byte packet and calls `send_feature()`.
   Add a test for the packet bytes in `test_keyboard.py`.
2. In `app.py`, add a `POST /api/<name>` route that calls it. Keep the `request.is_json` check
   (it stops other websites from posting to the API).
3. Add the control to `templates/index.html`.

Where to find packet formats: epomaker-controller (RGB, per-key colours, images for the screen), and
OpenRGB, which already supports this keyboard's lighting (`openrgb`, installed).
Do not send packets you don't know: wrong commands can change keyboard settings.

Ideas for what to build next, with how sure we are that each works: [UPGRADE.md](UPGRADE.md).

## Security

The server listens on `127.0.0.1` only, so other machines can't reach it. The API only accepts JSON,
which other websites can't send to it without permission.

## Known limits

- Wired only (`3151:4015`).
- The clock is set when you click; nothing syncs it automatically. Ideas: run `th80x-settime` at
  login or from a systemd timer.
- Epomaker's web Hub (hub.epomaker.com) doesn't work with this keyboard ("Device check failed").
