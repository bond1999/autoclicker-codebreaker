import json
import os
import time
import threading
import pyautogui
import keyboard  # requires: pip install keyboard

# ---------------- Globals ----------------
coordinates = {}
filename = "coordinates.json"
codebreaking_thread = None
stop_codebreaking = False
recording_mode = False
capture_order = [str(i) for i in range(10)] + ["delete", "confirm"]
current_index = 0

# ---------------- Load / Save ----------------
def load_coordinates():
    global coordinates
    if os.path.exists(filename):
        with open(filename, "r") as f:
            coordinates = json.load(f)
        print("✅ Loaded coordinates and progress.")
    else:
        print("⚠️ No coordinates found. Press F5 to record new ones.")
        coordinates.clear()

def save_coordinates():
    with open(filename, "w") as f:
        json.dump(coordinates, f, indent=4)

def reset_progress():
    """Reset last_attempt to 0000."""
    coordinates["last_attempt"] = "0000"
    save_coordinates()
    print("🔄 Progress reset to 0000.")

# ---------------- Click Helper ----------------
pyautogui.FAILSAFE = False   # disable top-left abort

def safe_click(x, y, delay=0.5, label=None):
    """Move and click reliably with PyAutoGUI"""
    try:
        print(f"   [DEBUG] Moving mouse to ({x}, {y}) for {label}")
        pyautogui.moveTo(x, y, duration=0.2)
        pyautogui.click(x, y)
        print(f"   👉 Clicked {label} at ({x}, {y})")
    except Exception as e:
        print(f"⚠️ Error clicking {label or 'unknown'} at ({x}, {y}): {e}")
    time.sleep(delay)

# ---------------- Recording Mode ----------------
def record_coordinates():
    global recording_mode, current_index, coordinates
    recording_mode = True
    current_index = 0
    coordinates.clear()
    print("🎯 Recording new coordinates... Click in order: 0-9, delete, confirm")
    print("👉 Move your mouse over each key and LEFT CLICK to capture.")

    while recording_mode and current_index < len(capture_order):
        if pyautogui.mouseDown():  # detect click
            x, y = pyautogui.position()
            key = capture_order[current_index]
            coordinates[key] = (x, y)
            print(f"Recorded {key} → {x}, {y}")
            current_index += 1
            time.sleep(0.5)  # debounce

    if current_index >= len(capture_order):
        coordinates["last_attempt"] = "0000"
        save_coordinates()
        print("✅ Finished recording all keys (0-9, delete, confirm).")
    recording_mode = False

# ---------------- Codebreaking Logic ----------------
def codebreaking_loop():
    global stop_codebreaking
    start = int(coordinates.get("last_attempt", "0000"))

    for attempt in range(start, 10000):  # 0000 → 9999
        if stop_codebreaking:
            print("🛑 Codebreaking stopped.")
            break

        code = f"{attempt:04d}"
        print(f"🔢 Trying code: {code}")

        # Type digits
        for digit in code:
            if stop_codebreaking:
                break
            x, y = coordinates[digit]
            safe_click(x, y, delay=0.8, label=f"digit {digit}")

        if stop_codebreaking:
            break

        # Confirm
        cx, cy = coordinates["confirm"]
        safe_click(cx, cy, delay=1.0, label="confirm")

        # Delete (clear input)
        dx, dy = coordinates["delete"]
        safe_click(dx, dy, delay=1.0, label="delete")

        # Save progress AFTER attempt finishes
        coordinates["last_attempt"] = code
        save_coordinates()

        # Tiny gap before next attempt
        time.sleep(0.5)

def start_codebreaking():
    global codebreaking_thread, stop_codebreaking
    stop_codebreaking = False
    codebreaking_thread = threading.Thread(target=codebreaking_loop, daemon=True)
    codebreaking_thread.start()

# ---------------- Exit ----------------
def emergency_exit():
    global stop_codebreaking
    print("👋 Exiting program.")
    stop_codebreaking = True
    time.sleep(0.5)
    os._exit(0)  # hard exit always works

# ---------------- Main ----------------
def main():
    print("🔑 Codebreaker ready.")
    load_coordinates()
    print("👉 Press F5 to (re)record coordinates.")
    if coordinates:
        print("👉 Press F6 to start/resume Codebreaking from", coordinates.get("last_attempt", "0000"))
    print("👉 Press Delete to reset progress to 0000.")
    print("👉 Press Esc to quit immediately.")

    # Hotkeys
    keyboard.add_hotkey("f5", record_coordinates)
    keyboard.add_hotkey("f6", start_codebreaking)
    keyboard.add_hotkey("delete", reset_progress)
    keyboard.add_hotkey("esc", emergency_exit)

    # Block until exit
    keyboard.wait()

if __name__ == "__main__":
    main()
