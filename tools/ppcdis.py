#!/usr/bin/env python3
"""Offline PowerPC helper over the XBDM dumps in build/dumps (tools/xbdm_dump.py).
  python tools/ppcdis.py exports                 kernel ordinal -> address (PE export table)
  python tools/ppcdis.py dis <addr|ord:N> [n]    disassemble n instructions (default 80)
  python tools/ppcdis.py xref <addr|ord:N>       direct b/bl to addr + lis/addi|ori|lwz pairs building it"""
import glob, os, struct, sys
from capstone import Cs, CS_ARCH_PPC, CS_MODE_32, CS_MODE_BIG_ENDIAN

ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "build", "dumps")
IMAGES = []  # (base, bytes, name)
for p in glob.glob(os.path.join(ROOT, "*.bin")):
    name, base = os.path.basename(p)[:-4].rsplit("_", 1)
    IMAGES.append((int(base, 16), open(p, "rb").read(), name))
KRNL = next(i for i in IMAGES if i[2] == "xboxkrnl.exe")
md = Cs(CS_ARCH_PPC, CS_MODE_32 | CS_MODE_BIG_ENDIAN)


def image_of(addr):
    for b, d, n in IMAGES:
        if b <= addr < b + len(d):
            return b, d, n
    raise ValueError(f"0x{addr:08X} no esta en ningun volcado")


def u32(addr):
    b, d, _ = image_of(addr)
    return struct.unpack_from(">I", d, addr - b)[0]


def exports():
    b, d, _ = KRNL
    pe = struct.unpack_from("<I", d, 0x3C)[0]
    opt = pe + 24
    magic = struct.unpack_from("<H", d, opt)[0]
    dd = opt + (96 if magic == 0x10B else 112)
    rva = struct.unpack_from("<I", d, dd)[0]  # export directory RVA
    nfun, = struct.unpack_from("<I", d, rva + 20)
    funcs, = struct.unpack_from("<I", d, rva + 28)
    obase, = struct.unpack_from("<I", d, rva + 16)
    out = {}
    for i in range(nfun):
        frva = struct.unpack_from("<I", d, funcs + 4 * i)[0]
        if frva:
            out[obase + i] = b + frva
    return out


def resolve(s):
    if s.startswith("ord:"):
        return exports()[int(s[4:])]
    return int(s, 16)


def dis(addr, n=80):
    b, d, name = image_of(addr)
    off = addr - b
    for ins in md.disasm(d[off:off + 4 * n], addr):
        print(f"{ins.address:08X}  {ins.mnemonic:8s} {ins.op_str}")


def xref(target):
    hi, lo = (target >> 16) & 0xFFFF, target & 0xFFFF
    hi_adj = ((target + 0x8000) >> 16) & 0xFFFF  # addi sign-extends the low half
    for b, d, name in IMAGES:
        n = len(d) // 4
        words = struct.unpack(f">{n}I", d[:n * 4])
        for i, w in enumerate(words):
            pc = b + 4 * i
            op = w >> 26
            if op == 18:  # b / bl
                disp = w & 0x03FFFFFC
                if disp & 0x02000000:
                    disp -= 0x04000000
                tgt = disp if (w & 2) else pc + disp
                if tgt == target:
                    print(f"{name} {pc:08X}  {'bl' if w & 1 else 'b'} -> {target:08X}")
            elif op == 15 and (w & 0xFFFF) in (hi, hi_adj):  # lis rD, hi
                rd = (w >> 21) & 31
                for j in range(i + 1, min(i + 12, n)):
                    w2 = words[j]
                    op2 = w2 >> 26
                    if op2 in (14, 24, 32) and ((w2 >> 16) & 31) == rd and (w2 & 0xFFFF) == lo:
                        print(f"{name} {pc:08X}  lis/{ {14: 'addi', 24: 'ori', 32: 'lwz'}[op2]} construye {target:08X}")
                        break


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "exports":
        for o, a in sorted(exports().items()):
            print(o, f"{a:08X}")
    elif cmd == "dis":
        dis(resolve(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else 80)
    elif cmd == "xref":
        xref(resolve(sys.argv[2]))
