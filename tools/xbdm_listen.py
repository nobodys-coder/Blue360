#!/usr/bin/env python3
"""Live console debug output (DbgPrint) over XBDM's notification channel, like xbWatson but in a terminal/file.
Lines arrive the moment they are printed, so they survive a freeze that never reaches the on-disk log.
Usage: python tools/xbdm_listen.py [ip] [out.log]   (Ctrl+C to stop)"""
import socket, sys, time

IP = sys.argv[1] if len(sys.argv) > 1 else "192.168.10.15"
OUT = sys.argv[2] if len(sys.argv) > 2 else None


def listen():
    s = socket.create_connection((IP, 730), timeout=10)
    f = s.makefile("rb")
    banner = f.readline().decode("latin-1").strip()  # "201- connected"
    s.sendall(b"notify reconnectport=7310\r\n")  # XBDM 2.0 requires a reconnect port
    reply = f.readline().decode("latin-1").strip()   # "205- now a notification channel"
    print(f"# {banner} | {reply}", flush=True)
    if not reply.startswith("205"):
        raise SystemExit("XBDM no acepto el canal de notificaciones")
    s.settimeout(60)  # a frozen console never closes the socket: time out and reconnect
    log = open(OUT, "a", encoding="utf-8") if OUT else None
    for raw in f:
        line = raw.decode("latin-1").rstrip("\r\n")
        if line.startswith("debugstr "):  # debugstr thread=N [lf|cr|crlf] string=...
            i = line.find("string=")
            line = line[i + 7:] if i >= 0 else line
        stamp = time.strftime("%H:%M:%S")
        print(f"{stamp} {line}", flush=True)
        if log:
            log.write(f"{stamp} {line}\n")
            log.flush()


if __name__ == "__main__":
    while True:  # keep listening across console reboots/freezes
        try:
            listen()
        except KeyboardInterrupt:
            break
        except (OSError, SystemExit) as e:
            print(f"{time.strftime('%H:%M:%S')} # sin conexion ({e}); reintentando...", flush=True)
            time.sleep(3)
