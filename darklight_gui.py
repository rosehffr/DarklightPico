import queue
import threading
import time
import matplotlib.pyplot as plt
import matplotlib.animation as animation
from collections import deque
import tkinter as tk
from tkinter import messagebox
import customtkinter as ctk
import serial
import serial.tools.list_ports

BAUD = 9600

def find_pico():
    ports = serial.tools.list_ports.comports()
    for p in ports:
        if "Pico" in p.description:
            return p.device
    return None

PORT = find_pico()

if PORT is None:
    print("Pico not found, check USB connection")
    exit()

print(f"Found Pico on {PORT}")

PALETTE = {
    "bg": "#EAF3FF",
    "panel": "#F6FBFF",
    "panel_border": "#CFE2F7",
    "panel_shadow": "#D7E9FB",
    "text": "#1E3A5F",
    "muted": "#6C88A9",
    "accent": "#4FA5FF",
    "accent_hover": "#2F8FEE",
    "accent_border": "#2E86DC",
    "accent_soft": "#E3F1FF",
    "ok": "#2D9C77",
    "danger": "#D25676",
    "log_bg": "#F1F8FF",
}

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

ser = None
try:
    ser = serial.Serial(PORT, BAUD, timeout=1)
    time.sleep(2)
except Exception:
    ser = None

rx_queue = queue.Queue()

dac_state = {1: False, 2: False}
dac_buttons = {}
adc_data = deque(maxlen=100)
adc_times = deque(maxlen=100)
adc_start_time = time.time()


def read_serial():
    while True:
        try:
            if ser is None or not ser.is_open:
                time.sleep(0.2)
                continue
            line = ser.readline().decode(errors="replace").strip()
            if line:
                rx_queue.put(line)
        except Exception:
            time.sleep(0.1)


def show_help(title, body):
    messagebox.showinfo(title, body)


def append_log(message):
    timestamp = time.strftime("%H:%M:%S")
    event_log.configure(state="normal")
    event_log.insert("end", f"[{timestamp}] {message}\n")
    event_log.see("end")
    event_log.configure(state="disabled")


def send_led(n):
    msg = f"LED:{n}\n"
    append_log(f"TX  {msg.strip()}")
    if ser is None or not ser.is_open:
        append_log("ERR Serial not connected")
        return
    try:
        ser.write(msg.encode())
    except Exception:
        append_log("ERR Failed to send to serial")


def send_dac_power(n):
    if dac_state[n]:
        msg = f"DAC:POWER:OFF:{n}\n"
    else:
        msg = f"DAC:POWER:ON:{n}\n"
    append_log(f"TX  {msg.strip()}")
    if ser is None or not ser.is_open:
        append_log("ERR Serial not connected")
        return
    try:
        ser.write(msg.encode())
    except Exception:
        append_log("ERR Failed to send to serial")


def send_dac_high(n):
    msg = f"DAC:HIGH:{n}\n"
    append_log(f"TX  {msg.strip()}")
    if ser is None or not ser.is_open:
        append_log("ERR Serial not connected")
        return
    try:
        ser.write(msg.encode())
    except Exception:
        append_log("ERR Failed to send")


def send_dac_low(n):
    msg = f"DAC:LOW:{n}\n"
    append_log(f"TX  {msg.strip()}")
    if ser is None or not ser.is_open:
        append_log("ERR Serial not connected")
        return
    try:
        ser.write(msg.encode())
    except Exception:
        append_log("ERR Failed to send")


def send_voltage():
    dacnum = int(dac_select.get())
    raw = volt_entry.get().strip()
    try:
        voltage = float(raw)
        assert 0.0 <= voltage <= 5.0
    except Exception:
        append_log("ERR Voltage must be a number between 0.00 and 5.00")
        return
    msg = f"DAC:VOLT:{dacnum}:{voltage:.2f}\n"
    append_log(f"TX  {msg.strip()}")
    if ser is None or not ser.is_open:
        append_log("ERR Serial not connected")
        return
    try:
        ser.write(msg.encode())
    except Exception:
        append_log("ERR Failed to send")


def send_adc_read(channel):
    msg = f"ADC:READ:{channel}\n"
    append_log(f"TX  {msg.strip()}")
    if ser is None or not ser.is_open:
        append_log("ERR Serial not connected")
        return
    try:
        ser.write(msg.encode())
    except Exception:
        append_log("ERR Failed to send")


def open_adc_graph():
    fig, ax = plt.subplots()
    fig.patch.set_facecolor('#EAF3FF')
    ax.set_facecolor('#F1F8FF')
    ax.set_title("ADC Live Readings", color='#1E3A5F')
    ax.set_xlabel("Time (s)", color='#1E3A5F')
    ax.set_ylabel("Raw Value (0-4095)", color='#1E3A5F')
    ax.tick_params(colors='#1E3A5F')
    line, = ax.plot([], [], color='#4FA5FF', linewidth=1.5)

    def update(frame):
        if len(adc_data) > 0:
            line.set_data(list(adc_times), list(adc_data))
            ax.relim()
            ax.autoscale_view()
        return line,

    ani = animation.FuncAnimation(fig, update, interval=200, blit=True)
    plt.tight_layout()
    plt.show()


def poll():
    while not rx_queue.empty():
        line = rx_queue.get()
        status_value.configure(text="Connected", text_color=PALETTE["ok"])
        append_log(f"RX  {line}")
        if ":POWER:ON" in line:
            dacnum = int(line.split(":")[1])
            dac_state[dacnum] = True
            dac_buttons[dacnum].configure(fg_color="#2D9C77", border_color="#2D9C77")
        elif ":POWER:OFF" in line:
            dacnum = int(line.split(":")[1])
            dac_state[dacnum] = False
            dac_buttons[dacnum].configure(fg_color=PALETTE["danger"], border_color=PALETTE["danger"])
        if ":VOLT:" in line and ":OK" in line:
            append_log(f"✓ {line}")
        if ":HIGH:OK" in line:
            append_log(f"✓ {line}")
        elif ":LOW:OK" in line:
            append_log(f"✓ {line}")
        if line.startswith("ADC:") and "ERROR" not in line:
            parts = line.split(":")
            if len(parts) == 4:
                raw = int(parts[2])
                voltage = float(parts[3])
                adc_data.append(raw)
                adc_times.append(time.time() - adc_start_time)
                append_log(f"ADC ch{parts[1]} raw={raw} voltage={voltage:.4f}V")

    if ser is None or not ser.is_open:
        status_value.configure(text="Disconnected", text_color=PALETTE["danger"])

    window.after(100, poll)


def on_close():
    try:
        if ser is not None and ser.is_open:
            ser.close()
    finally:
        window.destroy()


def make_layered_card(parent, corner_radius=20):
    shadow = ctk.CTkFrame(
        parent,
        fg_color=PALETTE["panel_shadow"],
        corner_radius=corner_radius + 2,
        border_width=0,
    )
    card = ctk.CTkFrame(
        shadow,
        fg_color=PALETTE["panel"],
        corner_radius=corner_radius,
        border_width=1,
        border_color=PALETTE["panel_border"],
    )
    card.pack(fill="both", expand=True, padx=(2, 0), pady=(2, 0))
    return shadow, card


def add_button_hover_effect(button):
    def on_enter(_event):
        button.configure(fg_color=PALETTE["accent_hover"], border_color=PALETTE["accent_border"])
    def on_leave(_event):
        button.configure(fg_color=PALETTE["accent"], border_color=PALETTE["accent"])
    button.bind("<Enter>", on_enter)
    button.bind("<Leave>", on_leave)


# ── Window ──────────────────────────────────────────────────────────────────
window = ctk.CTk()
window.title("DarkLight Controller")
window.geometry("860x700")
window.minsize(680, 500)
window.configure(fg_color=PALETTE["bg"])
window.protocol("WM_DELETE_WINDOW", on_close)

# ── Menu bar ────────────────────────────────────────────────────────────────
menu_bar = tk.Menu(window)
help_menu = tk.Menu(menu_bar, tearoff=0)
help_menu.add_command(label="LED Help", command=lambda: show_help("LED Help",
    "The PCB has 4 onboard LEDs (1-4).\n"
    "Click an LED button to toggle it on or off.\n"
    "The button confirms state only when the Pico responds."))
help_menu.add_command(label="DAC Help", command=lambda: show_help("DAC Help",
    "The PCB has 2 DACs (AD5628) for analog voltage output.\n"
    "DAC 1 is the lower board, DAC 2 is the upper board.\n"
    "Power on the DAC first, then set a voltage between 0-5V.\n"
    "Output appears on DAC pin A by default."))
help_menu.add_command(label="ADC Help", command=lambda: show_help("ADC Help",
    "The MAX1229 ADC reads scintillator amplifier output.\n"
    "Select a channel (0-11) and click Read ADC for a single reading.\n"
    "Click Live Graph to open a real-time plot of readings over time.\n"
    "Raw values range from 0-4095, voltage from 0-2.5V."))
help_menu.add_separator()
help_menu.add_command(label="About", command=lambda: show_help("About",
    "DarkLight Controller\n"
    "Raspberry Pi Pico companion GUI.\n"
    "Controls DACs, LEDs, and ADC over USB serial."))
menu_bar.add_cascade(label="Help", menu=help_menu)
window.config(menu=menu_bar)

# ── Layout ──────────────────────────────────────────────────────────────────
window.grid_rowconfigure(0, weight=1)
window.grid_columnconfigure(0, weight=1)

main = ctk.CTkFrame(window, fg_color="transparent")
main.grid(row=0, column=0, sticky="nsew", padx=14, pady=14)
main.grid_rowconfigure(1, weight=1)
main.grid_columnconfigure(0, weight=1)

# ── Header ───────────────────────────────────────────────────────────────────
header = ctk.CTkFrame(main, fg_color="transparent")
header.grid(row=0, column=0, sticky="ew", pady=(0, 10))
header.grid_columnconfigure(0, weight=1)

ctk.CTkLabel(
    header,
    text="DarkLight Controller",
    font=ctk.CTkFont(family="Avenir Next", size=24, weight="bold"),
    text_color=PALETTE["text"],
).grid(row=0, column=0, sticky="w")

status_chip = ctk.CTkFrame(
    header,
    fg_color=PALETTE["accent_soft"],
    corner_radius=14,
    border_width=1,
    border_color=PALETTE["panel_border"],
)
status_chip.grid(row=0, column=1, sticky="e")

status_value = ctk.CTkLabel(
    status_chip,
    text="Connected" if (ser is not None and ser.is_open) else "Disconnected",
    font=ctk.CTkFont(family="Avenir Next", size=11, weight="bold"),
    text_color=PALETTE["ok"] if (ser is not None and ser.is_open) else PALETTE["danger"],
)
status_value.pack(padx=14, pady=7)

# ── Content columns ──────────────────────────────────────────────────────────
content = ctk.CTkFrame(main, fg_color="transparent")
content.grid(row=1, column=0, sticky="nsew")
content.grid_rowconfigure(0, weight=1)
content.grid_columnconfigure(0, weight=3)
content.grid_columnconfigure(1, weight=2)

left_col = ctk.CTkFrame(content, fg_color="transparent")
left_col.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
left_col.grid_columnconfigure(0, weight=1)

right_col = ctk.CTkFrame(content, fg_color="transparent")
right_col.grid(row=0, column=1, sticky="nsew")
right_col.grid_rowconfigure(1, weight=1)
right_col.grid_columnconfigure(0, weight=1)

# ── Controls card (left) ─────────────────────────────────────────────────────
controls_shadow, controls_card = make_layered_card(left_col)
controls_shadow.grid(row=0, column=0, sticky="nsew")

# LED Controls
ctk.CTkLabel(
    controls_card,
    text="LED Controls",
    font=ctk.CTkFont(family="Avenir Next", size=16, weight="bold"),
    text_color=PALETTE["text"],
).pack(anchor="w", padx=14, pady=(12, 8))

button_grid = ctk.CTkFrame(controls_card, fg_color="transparent")
button_grid.pack(fill="x", padx=12, pady=(0, 12))
for col in range(2):
    button_grid.grid_columnconfigure(col, weight=1)

for idx, led in enumerate(range(1, 5)):
    row = idx // 2
    col = idx % 2
    led_btn = ctk.CTkButton(
        button_grid,
        text=f"LED {led}",
        height=34,
        corner_radius=12,
        border_width=1,
        border_color=PALETTE["accent"],
        fg_color=PALETTE["accent"],
        hover_color=PALETTE["accent_hover"],
        text_color="#FFFFFF",
        font=ctk.CTkFont(family="Avenir Next", size=12, weight="bold"),
        command=lambda n=led: send_led(n),
    )
    led_btn.grid(row=row, column=col, sticky="ew", padx=6, pady=6)
    add_button_hover_effect(led_btn)

# DAC Controls
ctk.CTkLabel(
    controls_card,
    text="DAC Controls",
    font=ctk.CTkFont(family="Avenir Next", size=16, weight="bold"),
    text_color=PALETTE["text"],
).pack(anchor="w", padx=14, pady=(12, 8))

dac_grid = ctk.CTkFrame(controls_card, fg_color="transparent")
dac_grid.pack(fill="x", padx=12, pady=(0, 12))
for col in range(2):
    dac_grid.grid_columnconfigure(col, weight=1)

for idx, dac in enumerate([1, 2]):
    dac_btn = ctk.CTkButton(
        dac_grid,
        text=f"DAC {dac} Power",
        height=34,
        corner_radius=12,
        border_width=1,
        border_color=PALETTE["danger"],
        fg_color=PALETTE["danger"],
        hover_color="#B03060",
        text_color="#FFFFFF",
        font=ctk.CTkFont(family="Avenir Next", size=12, weight="bold"),
        command=lambda n=dac: send_dac_power(n),
    )
    dac_btn.grid(row=0, column=idx, sticky="ew", padx=6, pady=6)
    dac_buttons[dac] = dac_btn

# Set Voltage
ctk.CTkLabel(
    controls_card,
    text="Set Voltage",
    font=ctk.CTkFont(family="Avenir Next", size=14, weight="bold"),
    text_color=PALETTE["text"],
).pack(anchor="w", padx=14, pady=(12, 4))

volt_frame = ctk.CTkFrame(controls_card, fg_color="transparent")
volt_frame.pack(fill="x", padx=12, pady=(0, 12))

ctk.CTkLabel(volt_frame, text="DAC:", text_color=PALETTE["text"]).pack(side="left")
dac_select = ctk.CTkComboBox(volt_frame, values=["1", "2"], width=60)
dac_select.pack(side="left", padx=(4, 12))
dac_select.set("1")

ctk.CTkLabel(volt_frame, text="Volts (0-5):", text_color=PALETTE["text"]).pack(side="left")
volt_entry = ctk.CTkEntry(volt_frame, width=80, placeholder_text="0.00")
volt_entry.pack(side="left", padx=(4, 12))

ctk.CTkButton(
    volt_frame,
    text="Set Voltage",
    height=34,
    corner_radius=12,
    fg_color=PALETTE["accent"],
    hover_color=PALETTE["accent_hover"],
    text_color="#FFFFFF",
    font=ctk.CTkFont(family="Avenir Next", size=12, weight="bold"),
    command=send_voltage,
).pack(side="left")

# Pin A Control
ctk.CTkLabel(
    controls_card,
    text="Pin A Control",
    font=ctk.CTkFont(family="Avenir Next", size=14, weight="bold"),
    text_color=PALETTE["text"],
).pack(anchor="w", padx=14, pady=(12, 4))

pin_frame = ctk.CTkFrame(controls_card, fg_color="transparent")
pin_frame.pack(fill="x", padx=12, pady=(0, 12))

ctk.CTkLabel(pin_frame, text="DAC:", text_color=PALETTE["text"]).pack(side="left")
pin_dac_select = ctk.CTkComboBox(pin_frame, values=["1", "2"], width=60)
pin_dac_select.pack(side="left", padx=(4, 12))
pin_dac_select.set("1")

ctk.CTkButton(
    pin_frame,
    text="Pin A HIGH",
    height=34,
    corner_radius=12,
    fg_color=PALETTE["ok"],
    hover_color="#1F7A5C",
    text_color="#FFFFFF",
    font=ctk.CTkFont(family="Avenir Next", size=12, weight="bold"),
    command=lambda: send_dac_high(int(pin_dac_select.get())),
).pack(side="left", padx=(0, 6))

ctk.CTkButton(
    pin_frame,
    text="Pin A LOW",
    height=34,
    corner_radius=12,
    fg_color=PALETTE["danger"],
    hover_color="#B03060",
    text_color="#FFFFFF",
    font=ctk.CTkFont(family="Avenir Next", size=12, weight="bold"),
    command=lambda: send_dac_low(int(pin_dac_select.get())),
).pack(side="left")

# ADC / Scintillator
ctk.CTkLabel(
    controls_card,
    text="ADC / Scintillator",
    font=ctk.CTkFont(family="Avenir Next", size=16, weight="bold"),
    text_color=PALETTE["text"],
).pack(anchor="w", padx=14, pady=(12, 8))

adc_frame = ctk.CTkFrame(controls_card, fg_color="transparent")
adc_frame.pack(fill="x", padx=12, pady=(0, 12))

ctk.CTkLabel(adc_frame, text="Channel:", text_color=PALETTE["text"]).pack(side="left")
adc_channel = ctk.CTkComboBox(adc_frame, values=[str(i) for i in range(12)], width=70)
adc_channel.pack(side="left", padx=(4, 12))
adc_channel.set("0")

ctk.CTkButton(
    adc_frame,
    text="Read ADC",
    height=34,
    corner_radius=12,
    fg_color=PALETTE["accent"],
    hover_color=PALETTE["accent_hover"],
    text_color="#FFFFFF",
    font=ctk.CTkFont(family="Avenir Next", size=12, weight="bold"),
    command=lambda: send_adc_read(int(adc_channel.get())),
).pack(side="left", padx=(0, 8))

ctk.CTkButton(
    adc_frame,
    text="Live Graph",
    height=34,
    corner_radius=12,
    fg_color=PALETTE["ok"],
    hover_color="#1F7A5C",
    text_color="#FFFFFF",
    font=ctk.CTkFont(family="Avenir Next", size=12, weight="bold"),
    command=open_adc_graph,
).pack(side="left")

# ── Connection card (right top) ───────────────────────────────────────────────
connection_shadow, connection_card = make_layered_card(right_col)
connection_shadow.grid(row=0, column=0, sticky="ew", pady=(0, 10))

ctk.CTkLabel(
    connection_card,
    text=f"Port: {PORT}",
    font=ctk.CTkFont(family="Avenir Next", size=12, weight="bold"),
    text_color=PALETTE["muted"],
).pack(anchor="w", padx=14, pady=(12, 4))

ctk.CTkLabel(
    connection_card,
    text=f"Baud: {BAUD}",
    font=ctk.CTkFont(family="Avenir Next", size=12, weight="bold"),
    text_color=PALETTE["muted"],
).pack(anchor="w", padx=14, pady=(0, 12))

# ── Event log (right bottom) ──────────────────────────────────────────────────
log_shadow, log_card = make_layered_card(right_col)
log_shadow.grid(row=1, column=0, sticky="nsew")
log_card.grid_rowconfigure(1, weight=1)
log_card.grid_columnconfigure(0, weight=1)

ctk.CTkLabel(
    log_card,
    text="Event Log",
    font=ctk.CTkFont(family="Avenir Next", size=16, weight="bold"),
    text_color=PALETTE["text"],
).grid(row=0, column=0, sticky="w", padx=14, pady=(12, 8))

event_log = ctk.CTkTextbox(
    log_card,
    fg_color=PALETTE["log_bg"],
    corner_radius=12,
    border_width=1,
    border_color=PALETTE["panel_border"],
    text_color=PALETTE["text"],
    font=ctk.CTkFont(family="Menlo", size=11),
)
event_log.grid(row=1, column=0, sticky="nsew", padx=14, pady=(0, 12))
event_log.configure(state="disabled")

# ── Start ─────────────────────────────────────────────────────────────────────
threading.Thread(target=read_serial, daemon=True).start()

append_log("UI ready")
if ser is not None and ser.is_open:
    append_log(f"Connected to {PORT} @ {BAUD}")
else:
    append_log(f"Could not open serial port {PORT}")

window.after(100, poll)
window.mainloop()