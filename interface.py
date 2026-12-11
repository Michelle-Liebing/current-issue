
# import tkinter as tk
# from tkinter import ttk
# import serial
# import serial.tools.list_ports
# from datetime import datetime

# # -----------------------------
# # SERIAL CONFIGURATION
# # -----------------------------

# PORT = "COM3"
# BAUD_RATE = 115200

# try:
#     esp32 = serial.Serial(PORT, BAUD_RATE, timeout=0.1)
#     connection_status = "CONNECTED"
# except serial.SerialException:
#     esp32 = None
#     connection_status = "DISCONNECTED"


# # -----------------------------
# # MAIN WINDOW
# # -----------------------------

# root = tk.Tk()
# root.title("TB Detection Prototype")
# root.geometry("750x550")
# root.configure(bg="#101827")

# # -----------------------------
# # COLORS
# # -----------------------------

# BG = "#101827"
# PANEL = "#1e293b"
# WHITE = "#ffffff"
# GREEN = "#22c55e"
# RED = "#ef4444"
# YELLOW = "#facc15"
# BLUE = "#38bdf8"


# # -----------------------------
# # HEADER
# # -----------------------------

# header = tk.Label(
#     root,
#     text="TB DETECTION SYSTEM",
#     font=("Arial", 23, "bold"),
#     bg=BG,
#     fg=WHITE
# )
# header.pack(pady=20)

# subtitle = tk.Label(
#     root,
#     text="ESP32 MACHINE MONITORING INTERFACE",
#     font=("Arial", 10),
#     bg=BG,
#     fg="#94a3b8"
# )
# subtitle.pack()


# # -----------------------------
# # CONNECTION STATUS
# # -----------------------------

# connection_label = tk.Label(
#     root,
#     text=f"USB CONNECTION: {connection_status}",
#     font=("Arial", 11, "bold"),
#     bg=BG,
#     fg=GREEN if esp32 else RED
# )
# connection_label.pack(pady=15)


# # -----------------------------
# # MACHINE STATUS PANEL
# # -----------------------------

# panel = tk.Frame(root, bg=PANEL, padx=30, pady=25)
# panel.pack(padx=40, pady=15, fill="x")

# tk.Label(
#     panel,
#     text="MACHINE STATUS",
#     font=("Arial", 13, "bold"),
#     bg=PANEL,
#     fg="#94a3b8"
# ).pack()

# status_label = tk.Label(
#     panel,
#     text="STANDBY",
#     font=("Arial", 28, "bold"),
#     bg=PANEL,
#     fg=RED
# )
# status_label.pack(pady=15)

# detail_label = tk.Label(
#     panel,
#     text="Waiting for machine activation",
#     font=("Arial", 11),
#     bg=PANEL,
#     fg=WHITE
# )
# detail_label.pack()


# # -----------------------------
# # INITIALIZATION INDICATOR
# # -----------------------------

# progress = ttk.Progressbar(
#     root,
#     orient="horizontal",
#     length=400,
#     mode="indeterminate"
# )

# progress.pack(pady=15)


# # -----------------------------
# # STATUS HISTORY
# # -----------------------------

# history_frame = tk.Frame(root, bg=PANEL, padx=15, pady=10)
# history_frame.pack(padx=40, pady=10, fill="both", expand=True)

# tk.Label(
#     history_frame,
#     text="SYSTEM ACTIVITY",
#     font=("Arial", 12, "bold"),
#     bg=PANEL,
#     fg=WHITE
# ).pack(anchor="w")

# history = tk.Listbox(
#     history_frame,
#     bg="#0f172a",
#     fg=WHITE,
#     font=("Consolas", 10),
#     height=7
# )
# history.pack(fill="both", expand=True, pady=10)


# def add_history(message):
#     timestamp = datetime.now().strftime("%H:%M:%S")
#     history.insert(tk.END, f"[{timestamp}] {message}")
#     history.yview(tk.END)


# # -----------------------------
# # UPDATE INTERFACE
# # -----------------------------

# def update_status(message):

#     if message == "STANDBY":
#         status_label.config(
#             text="STANDBY",
#             fg=RED
#         )

#         detail_label.config(
#             text="Waiting for machine activation"
#         )

#         progress.stop()

#     elif message == "INITIALIZING":
#         status_label.config(
#             text="INITIALIZING",
#             fg=YELLOW
#         )

#         detail_label.config(
#             text="Machine initialization in progress..."
#         )

#         progress.config(mode="indeterminate")
#         progress.start(10)

#     elif message == "READY":
#         status_label.config(
#             text="MACHINE READY",
#             fg=GREEN
#         )

#         detail_label.config(
#             text="Initialization completed successfully"
#         )

#         progress.stop()

#     add_history(message)


# # -----------------------------
# # READ ESP32 SERIAL DATA
# # -----------------------------

# def read_serial():

#     if esp32 and esp32.is_open:
#         try:
#             while esp32.in_waiting:
#                 message = esp32.readline().decode(
#                     "utf-8",
#                     errors="ignore"
#                 ).strip()

#                 if message:
#                     update_status(message)

#         except serial.SerialException:
#             connection_label.config(
#                 text="USB CONNECTION: DISCONNECTED",
#                 fg=RED
#             )

#     root.after(100, read_serial)


# # -----------------------------
# # START INTERFACE
# # -----------------------------

# add_history("Interface started")
# add_history(f"USB status: {connection_status}")

# read_serial()

# root.mainloop()

# if esp32 and esp32.is_open:
#     esp32.close()
