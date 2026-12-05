#!/usr/bin/env python3
# [haito] aura - Auto-Flash fuer Flipper Zero
#
# Ueberwacht haito_aura.fap in diesem Ordner und schreibt sie automatisch
# auf die SD-Karte des per USB angeschlossenen Flippers (Ordner apps/Tools).
#
# Start (macOS Terminal):   python3 ~/Documents/haito_aura/auto_flash.py
# Beenden:                  Ctrl-C
#
# WICHTIG: qFlipper muss geschlossen sein, sonst ist der USB-Port belegt.

import os, sys, glob, time, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
FAP = os.path.join(HERE, "haito_aura.fap")
REMOTE = "/ext/apps/Tools/haito_aura.fap"

try:
    import serial
except ImportError:
    print("Installiere pyserial ...")
    subprocess.run([sys.executable, "-m", "pip", "install", "--user", "--quiet", "pyserial"])
    import serial

PROMPT = b">: "
EOL = b"\r\n"

def find_port():
    for pat in ("/dev/cu.usbmodemflip_*", "/dev/cu.usbmodemflip*", "/dev/cu.usbmodem*", "/dev/ttyACM*"):
        c = sorted(glob.glob(pat))
        if c:
            return c[0]
    return None

def read_until(ser, token, timeout=6.0):
    end = time.time() + timeout
    buf = b""
    while time.time() < end:
        d = ser.read(512)
        if d:
            buf += d
        if token in buf:
            return buf
    return buf

def flash(port):
    data = open(FAP, "rb").read()
    ser = serial.Serial(port, 115200, timeout=0.2)
    try:
        ser.write(b"\r"); read_until(ser, PROMPT, 3)
        ser.write(b'storage mkdir "/ext/apps/Tools"\r'); read_until(ser, PROMPT, 3)
        ser.write(f'storage remove "{REMOTE}"\r'.encode()); read_until(ser, PROMPT, 3)
        CH = 8192
        for i in range(0, len(data), CH):
            part = data[i:i+CH]
            ser.write(f'storage write_chunk "{REMOTE}" {len(part)}\r'.encode())
            read_until(ser, EOL, 4)   # Echo der Befehlszeile
            read_until(ser, EOL, 4)   # Statuszeile
            ser.write(part)
            read_until(ser, PROMPT, 6)
    finally:
        ser.close()

def main():
    print("[haito] aura Auto-Flash")
    print("Ordner:", HERE)
    print("qFlipper bitte geschlossen halten. Beenden mit Ctrl-C.\n")
    last = 0
    while True:
        try:
            if os.path.exists(FAP):
                m = os.path.getmtime(FAP)
                if m != last:
                    port = find_port()
                    if not port:
                        print("Flipper nicht gefunden - USB pruefen, qFlipper schliessen.")
                        time.sleep(2); continue
                    time.sleep(0.6)  # warten bis Datei fertig geschrieben ist
                    try:
                        print(time.strftime("%H:%M:%S"), "flashe ->", port, "...", end=" ", flush=True)
                        flash(port); last = m
                        print("fertig. Neues Icon: Flipper einmal neu starten.")
                    except Exception as e:
                        print("Fehler:", e)
            time.sleep(1.0)
        except KeyboardInterrupt:
            print("\nBeendet."); break

if __name__ == "__main__":
    main()
