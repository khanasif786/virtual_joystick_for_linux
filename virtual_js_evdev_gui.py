#!/usr/bin/env python3
# See previous cell for full description (Linux evdev/uinput virtual joystick with Tk GUI)

import time
import tkinter as tk
from tkinter import ttk

from evdev import UInput, ecodes as e, AbsInfo

AXIS_MIN = -32768
AXIS_MAX =  32767
TRIG_MIN = 0
TRIG_MAX = 255
HAT_MIN  = -1
HAT_MAX  =  1

capabilities = {
    e.EV_KEY: [
        e.BTN_A, e.BTN_B, e.BTN_X, e.BTN_Y,
        e.BTN_TL, e.BTN_TR,
        e.BTN_SELECT, e.BTN_START, e.BTN_MODE,
        e.BTN_THUMBL, e.BTN_THUMBR,
        e.BTN_0, e.BTN_1, e.BTN_2, e.BTN_3, e.BTN_4,
        e.BTN_DPAD_UP, e.BTN_DPAD_DOWN, e.BTN_DPAD_LEFT, e.BTN_DPAD_RIGHT,
    ],
    e.EV_ABS: {
        e.ABS_X:  AbsInfo(value=0, min=AXIS_MIN, max=AXIS_MAX, fuzz=16, flat=128, resolution=0),
        e.ABS_Y:  AbsInfo(value=0, min=AXIS_MIN, max=AXIS_MAX, fuzz=16, flat=128, resolution=0),
        e.ABS_RX: AbsInfo(value=0, min=AXIS_MIN, max=AXIS_MAX, fuzz=16, flat=128, resolution=0),
        e.ABS_RY: AbsInfo(value=0, min=AXIS_MIN, max=AXIS_MAX, fuzz=16, flat=128, resolution=0),
        e.ABS_Z:  AbsInfo(value=0, min=TRIG_MIN, max=TRIG_MAX, fuzz=0, flat=0, resolution=0),
        e.ABS_RZ: AbsInfo(value=0, min=TRIG_MIN, max=TRIG_MAX, fuzz=0, flat=0, resolution=0),
        e.ABS_HAT0X: AbsInfo(value=0, min=HAT_MIN, max=HAT_MAX, fuzz=0, flat=0, resolution=0),
        e.ABS_HAT0Y: AbsInfo(value=0, min=HAT_MIN, max=HAT_MAX, fuzz=0, flat=0, resolution=0),
    }
}

class VirtualJoystickGUI:
    def __init__(self, root):
        self.root = root
        root.title("Virtual Joystick (evdev/uinput) - Simple GUI")
        root.geometry("980x640")
        self.status_var = tk.StringVar(value="Creating uinput device...")

        self.ui = UInput(events=capabilities, name="Virtual JS (evdev uinput)", bustype=e.BUS_USB, version=1)
        self.ui.syn()
        self.status("Ready. Check with jstest-gtk or `jstest /dev/input/js*`.")

        pad = 6
        status = ttk.Label(root, textvariable=self.status_var, anchor="w")
        status.pack(fill="x", padx=pad, pady=(pad, 0))

        main = ttk.Frame(root)
        main.pack(fill="both", expand=True, padx=pad, pady=pad)

        btn_frame = ttk.LabelFrame(main, text="Buttons")
        dpad_frame = ttk.LabelFrame(main, text="D-Pad (buttons + hat)")
        trig_frame = ttk.LabelFrame(main, text="Triggers (ABS_Z / ABS_RZ)")
        sticks_frame = ttk.LabelFrame(main, text="Analog Sticks (ABS_X/ABS_Y, ABS_RX/ABS_RY)")
        helper_frame = ttk.Frame(root)

        btn_frame.grid(row=0, column=0, sticky="nsew", padx=pad, pady=pad)
        dpad_frame.grid(row=1, column=0, sticky="nsew", padx=pad, pady=pad)
        trig_frame.grid(row=0, column=1, sticky="nsew", padx=pad, pady=pad)
        sticks_frame.grid(row=1, column=1, sticky="nsew", padx=pad, pady=pad)

        main.columnconfigure(0, weight=1)
        main.columnconfigure(1, weight=1)
        main.rowconfigure(0, weight=1)
        main.rowconfigure(1, weight=1)

        helper_frame.pack(fill="x", padx=pad, pady=(0, pad))

        self.buttons = [
            ("A", e.BTN_A), ("B", e.BTN_B), ("X", e.BTN_X), ("Y", e.BTN_Y),
            ("LB", e.BTN_TL), ("RB", e.BTN_TR),
            ("SELECT", e.BTN_SELECT), ("START", e.BTN_START), ("MODE", e.BTN_MODE),
            ("LS (press)", e.BTN_THUMBL), ("RS (press)", e.BTN_THUMBR),
            ("EXTRA_0", e.BTN_0), ("EXTRA_1", e.BTN_1), ("EXTRA_2", e.BTN_2),
            ("EXTRA_3", e.BTN_3), ("EXTRA_4", e.BTN_4),
        ]

        for i, (lbl, code) in enumerate(self.buttons):
            row, col = divmod(i, 4)
            self._make_button_widget(btn_frame, row, col, lbl, code)

        dpad_btns = [
            ("UP", e.BTN_DPAD_UP),
            ("DOWN", e.BTN_DPAD_DOWN),
            ("LEFT", e.BTN_DPAD_LEFT),
            ("RIGHT", e.BTN_DPAD_RIGHT),
        ]
        for i, (lbl, code) in enumerate(dpad_btns):
            b = ttk.Button(dpad_frame, text=f"DPAD {lbl} (btn)", command=lambda c=code, l=lbl: self.pulse_key(c, f"DPAD {l}"))
            b.grid(row=0, column=i, padx=pad, pady=pad, sticky="nsew")
        for i, (lbl, vx, vy) in enumerate([("CENTER", 0, 0), ("UP", 0, -1), ("DOWN", 0, 1), ("LEFT", -1, 0), ("RIGHT", 1, 0)]):
            b = ttk.Button(dpad_frame, text=f"Hat {lbl}", command=lambda x=vx, y=vy, l=lbl: self.set_hat(x, y, l))
            b.grid(row=1, column=i, padx=pad, pady=pad, sticky="nsew")
        for i in range(5):
            dpad_frame.columnconfigure(i, weight=1)

        self.lt = tk.IntVar(value=0)
        self.rt = tk.IntVar(value=0)
        ttk.Label(trig_frame, text="LT (ABS_Z)").grid(row=0, column=0, sticky="w", padx=pad, pady=pad)
        s_lt = ttk.Scale(trig_frame, from_=TRIG_MIN, to=TRIG_MAX, orient="horizontal",
                         command=lambda v: self.set_abs(e.ABS_Z, int(float(v)), target_var=self.lt, label="LT"))
        s_lt.grid(row=0, column=1, sticky="ew", padx=pad, pady=pad)
        ttk.Label(trig_frame, textvariable=self.lt).grid(row=0, column=2, sticky="e", padx=pad, pady=pad)

        ttk.Label(trig_frame, text="RT (ABS_RZ)").grid(row=1, column=0, sticky="w", padx=pad, pady=pad)
        s_rt = ttk.Scale(trig_frame, from_=TRIG_MIN, to=TRIG_MAX, orient="horizontal",
                         command=lambda v: self.set_abs(e.ABS_RZ, int(float(v)), target_var=self.rt, label="RT"))
        s_rt.grid(row=1, column=1, sticky="ew", padx=pad, pady=pad)
        ttk.Label(trig_frame, textvariable=self.rt).grid(row=1, column=2, sticky="e", padx=pad, pady=pad)
        trig_frame.columnconfigure(1, weight=1)

        self.lx = tk.IntVar(value=0)
        self.ly = tk.IntVar(value=0)
        self.rx = tk.IntVar(value=0)
        self.ry = tk.IntVar(value=0)
        self._make_stick_block(sticks_frame, "Left Stick (ABS_X/ABS_Y)",
                               self.lx, self.ly, e.ABS_X, e.ABS_Y)
        self._make_stick_block(sticks_frame, "Right Stick (ABS_RX/ABS_RY)",
                               self.rx, self.ry, e.ABS_RX, e.ABS_RY)

        ttk.Button(helper_frame, text="Pulse All Buttons", command=self.pulse_all_buttons).pack(side="left", padx=pad)
        ttk.Button(helper_frame, text="Center Sticks + Hat, Zero Triggers", command=self.reset_all).pack(side="left", padx=pad)

        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    def _make_button_widget(self, parent, row, col, label, code):
        frame = ttk.Frame(parent)
        frame.grid(row=row, column=col, padx=4, pady=4, sticky="nsew")
        parent.columnconfigure(col, weight=1)
        ttk.Label(frame, text=label).pack(anchor="w")
        ttk.Button(frame, text="Press", command=lambda c=code, l=label: self.key_press(c, l)).pack(side="left")
        ttk.Button(frame, text="Release", command=lambda c=code, l=label: self.key_release(c, l)).pack(side="left", padx=4)
        ttk.Button(frame, text="Pulse", command=lambda c=code, l=label: self.pulse_key(c, l)).pack(side="left")

    def _make_stick_block(self, parent, title, xv, yv, code_x, code_y):
        box = ttk.LabelFrame(parent, text=title)
        box.pack(fill="x", padx=6, pady=6)
        ttk.Label(box, text="X").grid(row=0, column=0, sticky="w", padx=6, pady=6)
        sx = ttk.Scale(box, from_=AXIS_MIN, to=AXIS_MAX, orient="horizontal",
                       command=lambda v: self.set_abs(code_x, int(float(v)), target_var=xv))
        sx.set(0)
        sx.grid(row=0, column=1, sticky="ew", padx=6, pady=6)
        ttk.Label(box, textvariable=xv).grid(row=0, column=2, sticky="e", padx=6, pady=6)

        ttk.Label(box, text="Y").grid(row=1, column=0, sticky="w", padx=6, pady=6)
        sy = ttk.Scale(box, from_=AXIS_MIN, to=AXIS_MAX, orient="horizontal",
                       command=lambda v: self.set_abs(code_y, int(float(v)), target_var=yv))
        sy.set(0)
        sy.grid(row=1, column=1, sticky="ew", padx=6, pady=6)
        ttk.Label(box, textvariable=yv).grid(row=1, column=2, sticky="e", padx=6, pady=6)
        box.columnconfigure(1, weight=1)

    def status(self, msg):
        self.status_var.set(msg)

    def key_press(self, code, label=""):
        self.ui.write(e.EV_KEY, code, 1)
        self.ui.syn()
        self.status(f"Pressed {label}")

    def key_release(self, code, label=""):
        self.ui.write(e.EV_KEY, code, 0)
        self.ui.syn()
        self.status(f"Released {label}")

    def pulse_key(self, code, label=""):
        self.ui.write(e.EV_KEY, code, 1)
        self.ui.syn()
        self.root.after(35, lambda: self._finish_pulse(code, label))

    def _finish_pulse(self, code, label):
        self.ui.write(e.EV_KEY, code, 0)
        self.ui.syn()
        self.status(f"Pulsed {label}")

    def set_abs(self, code, value, target_var=None, label=None):
        if code in (e.ABS_Z, e.ABS_RZ):
            value = max(TRIG_MIN, min(TRIG_MAX, int(value)))
            if target_var is not None: target_var.set(value)
        elif code in (e.ABS_HAT0X, e.ABS_HAT0Y):
            value = max(HAT_MIN, min(HAT_MAX, int(value)))
        else:
            value = max(AXIS_MIN, min(AXIS_MAX, int(value)))
            if target_var is not None: target_var.set(value)
        self.ui.write(e.EV_ABS, code, value)
        self.ui.syn()
        if label:
            self.status(f"{label} = {value}")

    def set_hat(self, x, y, label=""):
        self.set_abs(e.ABS_HAT0X, x)
        self.set_abs(e.ABS_HAT0Y, y)
        self.status(f"Hat {label} ({x},{y})")

    def pulse_all_buttons(self):
        for _, code in self.buttons:
            self.ui.write(e.EV_KEY, code, 1)
            self.ui.syn()
            time.sleep(0.02)
            self.ui.write(e.EV_KEY, code, 0)
            self.ui.syn()
        self.status("Pulsed all buttons")

    def reset_all(self):
        self.set_abs(e.ABS_HAT0X, 0)
        self.set_abs(e.ABS_HAT0Y, 0)
        for code in (e.ABS_X, e.ABS_Y, e.ABS_RX, e.ABS_RY):
            self.set_abs(code, 0)
        self.set_abs(e.ABS_Z, 0)
        self.set_abs(e.ABS_RZ, 0)
        self.status("Reset sticks/hat/triggers")

    def on_close(self):
        try:
            self.reset_all()
            time.sleep(0.02)
        except Exception:
            pass
        try:
            self.ui.close()
        except Exception:
            pass
        self.root.destroy()

def main():
    root = tk.Tk()
    app = VirtualJoystickGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()
