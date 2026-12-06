#!/usr/bin/env python3
"""Lee un reporte "kind: controller" (Manager > Mandos > Y, "Enviar mi mando") y dice, por boton,
que campo HID mueve y si Blue360 ya lo traduce al boton XInput correcto.
Uso: python tools/padreport.py logs/reports/report_12.txt
     python tools/padreport.py --selftest"""
import re
import sys

PAGES = {0x01: ("GD", {0x30: "X", 0x31: "Y", 0x32: "Z", 0x33: "Rx", 0x34: "Ry", 0x35: "Rz", 0x36: "Slider", 0x39: "Hat"}),
         0x02: ("Sim", {0xC4: "Accel", 0xC5: "Brake"}),
         0x0C: ("Consumer", {0x40: "Menu", 0x223: "AC Home", 0x224: "AC Back", 0xCD: "Play/Pause", 0xE9: "Vol+", 0xEA: "Vol-"})}
XI = {"UP": 0x0001, "DOWN": 0x0002, "LEFT": 0x0004, "RIGHT": 0x0008, "START": 0x0010, "BACK": 0x0020, "LS": 0x0040,
      "RS": 0x0080, "LB": 0x0100, "RB": 0x0200, "GUIDE": 0x0400, "A": 0x1000, "B": 0x2000, "X": 0x4000, "Y": 0x8000}


def usage_name(u):
    page, uid = u >> 16, u & 0xFFFF
    if page == 0x09:
        return "Button %d" % uid
    pname, names = PAGES.get(page, ("page 0x%02X" % page, {}))
    return "%s %s" % (pname, names.get(uid, "0x%02X" % uid))


def parse_desc(d):
    """HID report descriptor -> (input fields, has report IDs). Field bit offsets exclude the ID byte."""
    fields, stack, offs, has_ids = [], [], {}, False
    g = dict(page=0, lmin=0, size=0, count=0, rid=0)
    usages, umin, umax = [], None, None
    i = 0
    while i < len(d):
        b = d[i]
        if b == 0xFE:  # long item: FE size tag data
            i += 3 + (d[i + 1] if i + 1 < len(d) else 0)
            continue
        n = (0, 1, 2, 4)[b & 3]
        typ, tag = (b >> 2) & 3, b >> 4
        v = int.from_bytes(bytes(d[i + 1:i + 1 + n]), "little")
        sv = v - (1 << (8 * n)) if n and v >> (8 * n - 1) else v
        i += 1 + n
        if typ == 1:  # global
            if tag == 0: g["page"] = v
            elif tag == 1: g["lmin"] = sv
            elif tag == 7: g["size"] = v
            elif tag == 8: g["rid"], has_ids = v, True
            elif tag == 9: g["count"] = v
            elif tag == 10: stack.append(dict(g))
            elif tag == 11 and stack: g = stack.pop()
        elif typ == 2:  # local
            full = v if n == 4 else (g["page"] << 16) | v
            if tag == 0: usages.append(full)
            elif tag == 1: umin = full
            elif tag == 2: umax = full
        elif typ == 0:  # main
            if tag == 8:  # Input
                bit = offs.get(g["rid"], 0)
                lst = usages or (list(range(umin, umax + 1)) if umin is not None and umax is not None else [0])
                for k in range(g["count"]):
                    if not v & 1:  # constant = padding
                        fields.append(dict(rid=g["rid"], bit=bit, size=g["size"], array=not v & 2, lmin=g["lmin"],
                                           usage=lst[min(k, len(lst) - 1)], usages=lst))
                    bit += g["size"]
                offs[g["rid"]] = bit
            usages, umin, umax = [], None, None
    return fields, has_ids


def field_value(data, bit, size):
    raw = int.from_bytes(bytes(data), "little")
    return (raw >> bit) & ((1 << size) - 1)


def section(lines, title):
    """Lines after the one starting with title, up to the next blank line"""
    for i, ln in enumerate(lines):
        if ln.startswith(title):
            out = []
            for x in lines[i + 1:]:
                if not x.strip():
                    break
                out.append(x)
            return out
    return []


def analyze(text):
    text = text[text.find("Blue360 report"):].replace("\r", "")
    lines = text.split("\n")
    desc = [int(h, 16) for h in " ".join(section(lines, "descriptor ")).split()]
    fields, has_ids = parse_desc(desc)
    rest = {}
    for ln in section(lines, "at rest"):
        vals = [int(t.split("~")[0], 16) for t in ln.split(":", 1)[1].split()]
        if ln.startswith("new"):  # first seen on a press: the wizard compared it with zeros
            vals = vals[:1] + [0] * (len(vals) - 1) if has_ids else [0] * len(vals)
        rest[vals[0] if has_ids else 0] = vals
    rows = []
    for ln in section(lines, "steps"):
        key = ln.split()[0]
        if " | xinput " not in ln:
            rows.append((key, "-", "no lo detecto (el mando no tiene ese boton o no se pulso)"))
            continue
        diff, xi = ln.split(" | xinput ")
        m = re.match(r"([0-9A-F]{4}) lt(\d+) rt(\d+) lx(-?\d+) ly(-?\d+) rx(-?\d+) ry(-?\d+)", xi)
        btn, lt, rt, lx, ly, rx, ry = int(m.group(1), 16), *(int(x) for x in m.groups()[1:])
        ok = {"LT": lt > 0, "RT": rt > 0, "LS_RIGHT": lx > 8000, "LS_DOWN": ly < -8000,
              "RS_RIGHT": rx > 8000, "RS_DOWN": ry < -8000}.get(key, bool(btn & XI.get(key, 0)))
        verdict = "ok" if ok else ("MAL (xinput %04X)" % btn if btn else "FALTA")
        found = []
        for part in re.findall(r"id=0x([0-9A-F]{2})((?: b\d+:[0-9A-F]{2}>[0-9A-F]{2})+)", diff):
            rid = int(part[0], 16)
            base = list(rest.get(rid, []))
            changes = [(int(k), int(a, 16), int(b, 16)) for k, a, b in re.findall(r"b(\d+):([0-9A-F]{2})>([0-9A-F]{2})", part[1])]
            size = max([len(base)] + [k + 1 for k, _, _ in changes])
            old = base + [0] * (size - len(base))
            new = list(old)
            for k, a, b in changes:
                old[k], new[k] = a, b
            skip = 8 if has_ids else 0
            for f in fields:
                if f["rid"] != (rid if has_ids else 0):
                    continue
                o, nv = field_value(old, f["bit"] + skip, f["size"]), field_value(new, f["bit"] + skip, f["size"])
                if o == nv:
                    continue
                where = "id 0x%02X bit %d" % (rid, f["bit"])
                if f["array"]:
                    idx = nv - f["lmin"]
                    lst = f["usages"]
                    u = (lst[0] + idx) if len(lst) > 1 and lst == list(range(lst[0], lst[-1] + 1)) else (lst[idx] if 0 <= idx < len(lst) else None)
                    if nv and u is not None:
                        found.append("%s (array, %s)" % (usage_name(u), where))
                else:
                    found.append("%s %d>%d (%s)" % (usage_name(f["usage"]), o, nv, where))
        rows.append((key, verdict, "; ".join(found) or "bytes sin campo en el descriptor:" + diff))
    return rows


def selftest():
    desc = ("05 01 09 05 A1 01 85 01 05 09 19 01 29 08 15 00 25 01 75 01 95 08 81 02 "
            "05 01 09 30 15 00 26 FF 00 75 08 95 01 81 02 "
            "85 02 05 0C 19 00 2A FF 03 15 00 26 FF 03 75 10 95 01 81 00 C0")
    rep = ("id: 1\n---\nBlue360 report\nkind: controller\nversion: 3.3.0\n\ndescriptor 60 bytes:\n" + desc + "\n\n"
           "at rest (min~max):\nrest len=3 count=10: 01 00 7F~81\nnew  len=3 count=1: 02 23 02\n\n"
           "steps (byte:rest>pressed):\n"
           "A         id=0x01 b1:00>01 | xinput 1000 lt0 rt0 lx0 ly0 rx0 ry0\n"
           "GUIDE     id=0x02 b1:00>23 b2:00>02 | xinput 0000 lt0 rt0 lx0 ly0 rx0 ry0\n"
           "LS_RIGHT  id=0x01 b2:7F>FF | xinput 0000 lt0 rt0 lx32767 ly0 rx0 ry0\n"
           "B         -\n")
    rows = {k: (v, d) for k, v, d in analyze(rep)}
    assert rows["A"] == ("ok", "Button 1 0>1 (id 0x01 bit 0)"), rows["A"]
    assert rows["GUIDE"] == ("FALTA", "Consumer AC Home (array, id 0x02 bit 0)"), rows["GUIDE"]
    assert rows["LS_RIGHT"][0] == "ok" and rows["LS_RIGHT"][1].startswith("GD X 127>255"), rows["LS_RIGHT"]
    assert rows["B"][0] == "-"
    print("ok")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    if sys.argv[1] == "--selftest":
        selftest()
    else:
        with open(sys.argv[1], encoding="utf-8", errors="replace") as fh:
            body = fh.read()
        for key, verdict, what in analyze(body):
            print("%-9s %-18s %s" % (key, verdict, what))
