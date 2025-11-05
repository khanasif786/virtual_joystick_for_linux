Virtual Joystick GUI for Linux

A lightweight graphical tool that creates a virtual joystick device on Linux using uinput and python-evdev.
The application is intended for testing and development where a software-generated gamepad is useful.

Overview

This program creates a virtual joystick device that appears under /dev/input/js* and /dev/input/event*.
It provides a simple graphical interface for interacting with:

16+ digital buttons (A, B, X, Y, etc.)

Two analog sticks

Two analog triggers

A D-Pad, represented as both buttons and hat axes

Requirements

Linux system with kernel modules:

uinput

joydev

Python 3.7 or newer

python-evdev library

Installation

Load kernel modules

```
sudo modprobe uinput joydev
```


Install dependencies

```
sudo apt install python3-evdev
```
# or, if you prefer pip:
```
python3 -m pip install evdev
```


Run the application


```
python3 virtual_js_evdev_gui.py
```


If you receive a permission error related to /dev/uinput, run with sudo or add a udev rule that grants your user access.

Testing the Virtual Device

To confirm the virtual joystick is working, use one of the following tools:

```
sudo apt install jstest-gtk
jstest-gtk
```
# or
```
jstest /dev/input/js0
```


You should see the device listed and observe input events when interacting with the GUI.

Notes

Device indices (/dev/input/js0, /dev/input/js1, etc.) are assigned dynamically.
Stop or unplug other controllers if you want the virtual device to appear as js0.

The GUI is intentionally minimal and focuses on functional input testing rather than appearance.

License

Released under the MIT License.
Free to use, modify, and distribute with attribution.
