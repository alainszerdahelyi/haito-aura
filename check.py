#!/usr/bin/env python3
import os, sys, glob, time
try:
    import serial
except ImportError:
    import subprocess; subprocess.run([sys.executable,"-m","pip","install","--user","--quiet","pyserial"]); import serial
PROMPT=b">: "
def find_port():
    for pat in ("/dev/cu.usbmodemflip_*","/dev/cu.usbmodem*","/dev/ttyACM*"):
        c=sorted(glob.glob(pat))
        if c: return c[0]
def ru(ser,tok,t=3.0):
    end=time.time()+t; b=b""
    while time.time()<end:
        d=ser.read(512)
        if d: b+=d
        if tok in b: return b
    return b
def cmd(ser,c,t=3.0):
    ser.reset_input_buffer(); ser.write((c+"\r").encode())
    return ru(ser,PROMPT,t).decode(errors="replace")
port=find_port(); print("Port:",port)
if not port:
    print("Flipper nicht gefunden."); sys.exit()
ser=serial.Serial(port,115200,timeout=0.2); ser.write(b"\r"); ru(ser,PROMPT,3)
for p in ("/ext/apps/Tools/haito_aura.fap","/ext/apps/haito_aura.fap"):
    print("\n>>> stat",p)
    print(cmd(ser,f'storage stat "{p}"'))
print("\n>>> Inhalt /ext/apps/Tools:")
print(cmd(ser,'storage list "/ext/apps/Tools"'))
ser.close()
