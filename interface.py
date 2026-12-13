
import tkinter as tk
from tkinter import ttk
import serial
import serial.tools.list_ports
import numpy as np
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import winsound
from datetime import datetime, timedelta

# ==============================
# CONFIGURATION
# ==============================

SERIAL_PORT = "COM5"  # Change this if your ESP32 uses another port
BAUD_RATE = 115200

# ==============================
# MACHINE VARIABLES
# ==============================

machine_running = False
scan_progress = 0
serial_connection = None
stage = "IDLE"
lysis_finish_time = None
lysis_timer_id = None

# Simulated signal peaks
def generate_signal(x):
    baseline = 0.15 * np.sin(x * 0.25)

    peak1 = 2.5 * np.exp(-((x - 25) ** 2) / 18)
    peak2 = 1.8 * np.exp(-((x - 55) ** 2) / 30)
    peak3 = 2.2 * np.exp(-((x - 78) ** 2) / 22)

    return baseline + peak1 + peak2 + peak3


# ==============================
# MAIN WINDOW
# ==============================

root = tk.Tk()
root.title("TB Detection System")
root.geometry("1100x700")
root.configure(bg="#101827")

# ==============================
# COLORS
# ==============================

BG = "#101827"
PANEL = "#1E293B"
WHITE = "#FFFFFF"
GREEN = "#22C55E"
RED = "#EF4444"
BLUE = "#38BDF8"
GRAY = "#94A3B8"


# ==============================
# HEADER
# ==============================

header = tk.Frame(root, bg=BG)
header.pack(fill="x", padx=25, pady=15)

tk.Label(
    header,
    text="TB DETECTION SYSTEM",
    font=("Arial", 23, "bold"),
    fg=WHITE,
    bg=BG
).pack(side="left")

connection_label = tk.Label(
    header,
    text="● DISCONNECTED",
    font=("Arial", 11, "bold"),
    fg=RED,
    bg=BG
)
connection_label.pack(side="right")


# ==============================
# STATUS PANEL
# ==============================

status_frame = tk.Frame(root, bg=PANEL)
status_frame.pack(fill="x", padx=25, pady=10)

tk.Label(
    status_frame,
    text="MACHINE STATUS",
    font=("Arial", 12, "bold"),
    fg=GRAY,
    bg=PANEL
).pack(anchor="w", padx=15, pady=10)

status_label = tk.Label(
    status_frame,
    text="STANDBY",
    font=("Arial", 25, "bold"),
    fg=RED,
    bg=PANEL
)
status_label.pack(anchor="w", padx=15)

cartridge_label = tk.Label(
    status_frame,
    text="Cartridge: Not inserted",
    font=("Arial", 12),
    fg=WHITE,
    bg=PANEL
)
cartridge_label.pack(anchor="w", padx=15, pady=8)

# ==============================
# PROGRESS BAR
# ==============================

progress_label = tk.Label(
    status_frame,
    text="Scanning progress: 0%",
    font=("Arial", 11),
    fg=WHITE,
    bg=PANEL
)
progress_label.pack(anchor="w", padx=15)

progress = ttk.Progressbar(
    status_frame,
    orient="horizontal",
    length=700,
    mode="determinate",
    maximum=100
)
progress.pack(fill="x", padx=15, pady=15)


# ==============================
# GRAPH PANEL
# ==============================


# ==============================
# GRAPH PANEL - TWO CHANNELS
# ==============================

graph_frame = tk.Frame(root, bg=PANEL)
graph_frame.pack(fill="both", expand=True, padx=25, pady=10)

tk.Label(
    graph_frame,
    text="REAL-TIME FLUORESCENCE DETECTION",
    font=("Arial", 13, "bold"),
    fg=WHITE,
    bg=PANEL
).pack(anchor="w", padx=15, pady=10)

# Time in seconds
x_values = np.linspace(0, 10, 500)

# Illustrative wavelength trajectories
# GFP: peak at 488 nm, around 4.5 seconds
gfp_values = 450 + 38 * np.exp(
    -((x_values - 4.5) ** 2) / (2 * 0.45 ** 2)
)

# RFP: peak at 583 nm, around 5.0 seconds
rfp_values = 450 + 133 * np.exp(
    -((x_values - 5.0) ** 2) / (2 * 0.55 ** 2)
)

fig = Figure(figsize=(8, 3.5), dpi=100)
fig.patch.set_facecolor(PANEL)

ax = fig.add_subplot(111)
ax.set_facecolor("#111827")

ax.set_title("GFP and RFP Detection Channels", color=WHITE)
ax.set_xlabel("Time (seconds)", color=WHITE)
ax.set_ylabel("Wavelength (nm)", color=WHITE)

ax.tick_params(colors=WHITE)
ax.set_xlim(0, 10)
ax.set_ylim(440, 610)

for spine in ax.spines.values():
    spine.set_color(GRAY)

ax.grid(True, alpha=0.2)

# GFP green channel
gfp_line, = ax.plot(
    [], [],
    color="#22C55E",
    linewidth=2.5,
    label="GFP - 488 nm (rpoB)"
)

# RFP red channel
rfp_line, = ax.plot(
    [], [],
    color="#EF4444",
    linewidth=2.5,
    label="RFP - 583 nm (MPT64)"
)

ax.legend(
    facecolor=PANEL,
    labelcolor=WHITE,
    loc="upper right"
)

# Scanning cursor
cursor = ax.axvline(
    0,
    color=WHITE,
    linestyle="--",
    alpha=0.6
)

canvas = FigureCanvasTkAgg(fig, master=graph_frame)
canvas.draw()
canvas.get_tk_widget().pack(
    fill="both",
    expand=True,
    padx=10,
    pady=10
)

# Detection result display
result_label = tk.Label(
    graph_frame,
    text="Awaiting cartridge insertion...",
    font=("Arial", 12, "bold"),
    fg=GRAY,
    bg=PANEL,
    justify="left"
)

result_label.pack(anchor="w", padx=15, pady=10)


# ==============================
# ACTIVITY LOG
# ==============================

log_frame = tk.Frame(root, bg=PANEL)
log_frame.pack(fill="x", padx=25, pady=10)

tk.Label(
    log_frame,
    text="SYSTEM ACTIVITY",
    font=("Arial", 12, "bold"),
    fg=WHITE,
    bg=PANEL
).pack(anchor="w", padx=15, pady=5)

log_box = tk.Text(
    log_frame,
    height=5,
    bg="#111827",
    fg=GREEN,
    font=("Consolas", 10),
    state="disabled"
)
log_box.pack(fill="x", padx=15, pady=10)


def add_log(message):
    log_box.config(state="normal")
    log_box.insert("end", message + "\n")
    log_box.see("end")
    log_box.config(state="disabled")


# ==============================
# SERIAL CONNECTION
# ==============================

def connect_serial():
    global serial_connection

    try:
        serial_connection = serial.Serial(
            SERIAL_PORT,
            BAUD_RATE,
            timeout=0.01
        )

        connection_label.config(
            text="● CONNECTED",
            fg=GREEN
        )

        add_log("ESP32 connected successfully")

    except serial.SerialException as error:
        connection_label.config(
            text="● DISCONNECTED",
            fg=RED
        )

        add_log("Connection failed: " + str(error))


# ==============================
# MACHINE CONTROL
# ==============================

def play_lysis_beep():
    winsound.Beep(1000, 300)


def play_scan_beep():
    winsound.Beep(1500, 300)
    root.after(500, lambda: winsound.Beep(1500, 300))

def start_scanning():
    global machine_running, scan_progress
    global stage, lysis_finish_time, lysis_timer_id

    if machine_running:
        return

    machine_running = True
    stage = "LYSIS"
    scan_progress = 0

    # Update machine status
    status_label.config(
        text="CELL LYSIS",
        fg=BLUE
    )

    cartridge_label.config(
        text="Cartridge: INSERTED",
        fg=GREEN
    )

    # Reset progress
    progress["value"] = 0
    progress_label.config(
        text="Cell lysis: Initializing..."
    )

    # Reset graph
    gfp_line.set_data([], [])
    rfp_line.set_data([], [])
    cursor.set_xdata([0, 0])

    result_label.config(
        text="Preparing fluorescence scanning...",
        fg=BLUE
    )

    add_log("Cartridge detected")
    add_log("Cell lysis stage started")

    canvas.draw_idle()

    # Start 5-second countdown
    lysis_finish_time = datetime.now() + timedelta(seconds=5)

    lysis_countdown()


def lysis_countdown():
    global stage, lysis_timer_id

    if not machine_running or stage != "LYSIS":
        return

    remaining = max(
        0,
        int((lysis_finish_time - datetime.now()).total_seconds() + 0.999)
    )

    elapsed = 5 - remaining

    progress["value"] = elapsed * 20

    finish_time = lysis_finish_time.strftime("%H:%M:%S")

    progress_label.config(
        text=f"Cell lysis: {remaining} seconds remaining | ETA: {finish_time}"
    )

    result_label.config(
        text=f"CELL LYSIS IN PROGRESS\nEstimated completion: {remaining} seconds",
        fg=BLUE
    )

    if remaining <= 0:
        finish_lysis()
        return

    lysis_timer_id = root.after(1000, lysis_countdown)


def finish_lysis():
    global stage, lysis_timer_id

    if not machine_running or stage != "LYSIS":
        return

    stage = "SCANNING"
    lysis_timer_id = None

    play_lysis_beep()

    add_log("Cell lysis countdown completed")
    add_log("Fluorescence scanning started")

    status_label.config(
        text="SCANNING",
        fg=GREEN
    )

    progress["value"] = 0

    progress_label.config(
        text="Scanning progress: 0%"
    )

    result_label.config(
        text="FLUORESCENCE SCANNING\nGFP and RFP channels activated...",
        fg=GREEN
    )


def stop_scanning():
    global machine_running, scan_progress
    global stage, lysis_timer_id

    was_running = machine_running

    machine_running = False
    stage = "IDLE"
    scan_progress = 0

    # Cancel countdown if cartridge is removed during lysis
    if lysis_timer_id is not None:
        root.after_cancel(lysis_timer_id)
        lysis_timer_id = None

    status_label.config(
        text="STANDBY",
        fg=RED
    )

    cartridge_label.config(
        text="Cartridge: Not inserted",
        fg=WHITE
    )

    progress["value"] = 0

    progress_label.config(
        text="Scanning progress: 0%"
    )

    gfp_line.set_data([], [])
    rfp_line.set_data([], [])

    cursor.set_xdata([0, 0])

    result_label.config(
        text="Awaiting cartridge insertion...",
        fg=GRAY
    )

    canvas.draw_idle()

    if was_running:
        add_log("Cartridge removed")
        add_log("Machine returned to standby")


# ==============================
# READ ESP32 MESSAGES
# ==============================

def read_serial():
    if serial_connection and serial_connection.is_open:

        try:
            while serial_connection.in_waiting:
                message = serial_connection.readline().decode(
                    "utf-8",
                    errors="ignore"
                ).strip()

                if message == "CARTRIDGE_INSERTED":
                    start_scanning()

                elif message == "SCANNING_STARTED":
                    add_log("Scanning initialization received")

                elif message == "CARTRIDGE_REMOVED":
                    stop_scanning()

        except (serial.SerialException, OSError) as error:
            add_log("Serial communication error: " + str(error))

    root.after(50, read_serial)


# ==============================
# ANIMATED GRAPH
# ==============================


def animate_graph():
    global scan_progress, stage

    if machine_running and stage == "SCANNING":

        if scan_progress < 10:

            scan_progress += 0.05

            visible = x_values <= scan_progress

            gfp_line.set_data(
                x_values[visible],
                gfp_values[visible]
            )

            rfp_line.set_data(
                x_values[visible],
                rfp_values[visible]
            )

            cursor.set_xdata(
                [scan_progress, scan_progress]
            )

            progress["value"] = scan_progress * 10

            progress_label.config(
                text=f"Scanning progress: {int(scan_progress * 10)}%"
            )

            canvas.draw_idle()

            if scan_progress >= 10:

                stage = "COMPLETE"

                play_scan_beep()

                status_label.config(
                    text="SCAN COMPLETE",
                    fg=BLUE
                )

                result_label.config(
                    text=(
                        "SIMULATED RESULTS:\n"
                        "● TB target (MPT64): DETECTED\n"
                        "● rpoB resistance marker: DETECTED\n"
                        "\nIllustrative output only."
                    ),
                    fg=GREEN
                )

                add_log("Fluorescence scanning completed")
                add_log("Second completion beep activated")

    root.after(50, animate_graph)

# ==============================
# START APPLICATION
# ==============================

add_log("System initialized")
add_log("Waiting for cartridge insertion...")

connect_serial()

read_serial()
animate_graph()

root.mainloop()
