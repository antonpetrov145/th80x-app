#!/usr/bin/env python3
"""Talk to the Epomaker TH80 X (wired, USB 3151:4015) over Linux hidraw. Standard library only.

Run directly to set the screen clock to this PC's local time.
Packet format from strodgers/epomaker-controller (EpomakerTimeCommand), which lists 3151:4015.
"""
import fcntl, glob, os
from datetime import datetime

VID_PID = "00003151:00004015"
REPORT_LEN = 64
HIDIOCSFEATURE = 0xC0000000 | (REPORT_LEN << 16) | (ord("H") << 8) | 0x06


class KeyboardNotFound(Exception):
    pass


def time_packet(t):
    head = bytes.fromhex("28000000000000d7") + t.year.to_bytes(2, "big")
    return (head + bytes([t.month, t.day, t.hour, t.minute, t.second])).ljust(REPORT_LEN, b"\0")


def find_config_hidraw():
    """The keyboard has 3 HID interfaces; settings go to the vendor one (usage page 0xFFFF)."""
    for d in glob.glob("/sys/class/hidraw/hidraw*"):
        with open(f"{d}/device/uevent") as f:
            if VID_PID not in f.read():
                continue
        with open(f"{d}/device/report_descriptor", "rb") as f:
            if f.read(3) == b"\x06\xff\xff":
                return "/dev/" + os.path.basename(d)
    raise KeyboardNotFound("TH80 X not found: plug it in with the USB cable.")


def send_feature(packet):
    fd = os.open(find_config_hidraw(), os.O_RDWR)
    try:
        fcntl.ioctl(fd, HIDIOCSFEATURE, packet)
    finally:
        os.close(fd)


def set_clock(t=None):
    t = t or datetime.now()
    send_feature(time_packet(t))
    return t


if __name__ == "__main__":
    try:
        print(f"Keyboard clock set to {set_clock():%Y-%m-%d %H:%M:%S}")
    except (KeyboardNotFound, PermissionError) as e:
        raise SystemExit(e)
