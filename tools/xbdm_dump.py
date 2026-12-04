#!/usr/bin/env python3
"""Dump loaded console modules (xboxkrnl.exe, xam.xex, ...) over XBDM for offline reverse engineering.
Read-only: uses the XBDM 'modules' and 'getmem' commands. Output: build/dumps/<name>_<base>.bin
Usage: python tools/xbdm_dump.py [ip] [module ...]   (default: xboxkrnl.exe xam.xex; 'list' only lists modules)"""
import os, re, socket, sys

IP = sys.argv[1] if len(sys.argv) > 1 else "192.168.10.15"
WANT = sys.argv[2:] or ["xboxkrnl.exe", "xam.xex"]
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "build", "dumps")
CHUNK = 0x400


class Xbdm:
    def __init__(self, ip):
        self.s = socket.create_connection((ip, 730), timeout=15)
        self.f = self.s.makefile("rb")
        self.line()  # 201- connected

    def line(self):
        return self.f.readline().decode("latin-1").rstrip("\r\n")

    def cmd(self, c):
        self.s.sendall(c.encode("ascii") + b"\r\n")
        head = self.line()
        if head.startswith("202"):  # multiline response, ends with "."
            body = []
            while True:
                l = self.line()
                if l == ".":
                    return head, body
                body.append(l)
        if head.startswith("200"):
            return head, []
        raise RuntimeError(f"{c!r} -> {head}")


def modules(x):
    _, body = x.cmd("modules")
    mods = []
    for l in body:
        n = re.search(r'name="([^"]+)"', l)
        b = re.search(r"base=0x([0-9a-fA-F]+)", l)
        z = re.search(r"size=0x([0-9a-fA-F]+)", l)
        if n and b and z:
            mods.append((n.group(1), int(b.group(1), 16), int(z.group(1), 16)))
    return mods


def getmem(x, addr, length):
    _, body = x.cmd(f"getmem addr=0x{addr:08x} length=0x{length:x}")
    hexs = "".join(body)
    # unreadable bytes come back as "??": keep the offsets, fill with 0
    return bytes(0 if hexs[i:i + 2] == "??" else int(hexs[i:i + 2], 16) for i in range(0, len(hexs), 2))


def main():
    x = Xbdm(IP)
    mods = modules(x)
    for n, b, z in mods:
        print(f"{n:28s} base=0x{b:08X} size=0x{z:08X}")
    if WANT == ["list"]:
        return
    os.makedirs(OUT, exist_ok=True)
    for n, b, z in mods:
        if n.lower() not in [w.lower() for w in WANT]:
            continue
        path = os.path.join(OUT, f"{n}_{b:08X}.bin")
        with open(path, "wb") as fo:
            for off in range(0, z, CHUNK):
                fo.write(getmem(x, b + off, min(CHUNK, z - off)))
                if off % 0x40000 == 0:
                    print(f"  {n}: {off * 100 // z}%", flush=True)
        print(f"-> {path}")


if __name__ == "__main__":
    main()
