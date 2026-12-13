"""Restricted Intel HEX reader: types 00, 01, 04 only. No flash operations."""
import re
import sys
from pathlib import Path

def parse(text, low=0x08004000, high=0x08020000):
    base, eof, memory = 0, False, {}
    for n, line in enumerate(text.splitlines(), 1):
        if eof or not re.fullmatch(r":[0-9A-Fa-f]+", line) or len(line) % 2 != 1:
            raise ValueError(f"line {n}: syntax or trailing record")
        b = bytes.fromhex(line[1:])
        if len(b) < 5 or len(b) != b[0]+5 or sum(b)&255:
            raise ValueError(f"line {n}: length/checksum")
        count, offset, kind = b[0], int.from_bytes(b[1:3], "big"), b[3]
        data = b[4:-1]
        if kind == 4 and count == 2 and offset == 0:
            base = int.from_bytes(data, "big") << 16
        elif kind == 1 and count == 0 and offset == 0:
            eof = True
        elif kind == 0:
            start = base + offset
            if offset+count > 65536 or not low <= start <= start+count <= high:
                raise ValueError(f"line {n}: address policy")
            for i, value in enumerate(data):
                if start+i in memory:
                    raise ValueError(f"line {n}: overlap")
                memory[start+i] = value
        else:
            raise ValueError(f"line {n}: unsupported record")
    if not eof:
        raise ValueError("missing EOF")
    return memory

if __name__ == "__main__":
    for addr, value in sorted(parse(Path(sys.argv[1]).read_text()).items()):
        print(f"{addr:08X}: {value:02X}")
