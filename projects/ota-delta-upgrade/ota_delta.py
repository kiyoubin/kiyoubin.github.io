#!/usr/bin/env python3
"""OTA delta demo: block-hash diff, patch apply, integrity verification."""
import hashlib, random

BLOCK = 64

def blocks(data): return [data[i:i+BLOCK] for i in range(0, len(data), BLOCK)]
def digest(b): return hashlib.sha256(b).digest()[:8]

def make_delta(old, new):
    old_index = {digest(b): i for i, b in enumerate(blocks(old))}
    ops = []
    for b in blocks(new):
        h = digest(b)
        ops.append(("copy", old_index[h]) if h in old_index else ("data", b))
    return ops

def apply_delta(old, ops):
    old_blocks = blocks(old)
    return b"".join(old_blocks[payload] if op == "copy" else payload
                    for op, payload in ops)

if __name__ == "__main__":
    rng = random.Random(42)
    old = bytes(rng.randrange(256) for _ in range(64 * 200))
    new = bytearray(old)
    for _ in range(12):  # patch 12 blocks, like a firmware bugfix
        pos = rng.randrange(200) * BLOCK
        new[pos:pos+BLOCK] = bytes(rng.randrange(256) for _ in range(BLOCK))
    ops = make_delta(old, bytes(new))
    rebuilt = apply_delta(old, ops)
    delta_size = sum(len(p) + 9 if op == "data" else 9 for op, p in ops)
    ok = hashlib.sha256(rebuilt).hexdigest() == hashlib.sha256(bytes(new)).hexdigest()
    print(f"image={len(old)}B delta={delta_size}B saved={1-delta_size/len(old):.0%}")
    print(f"copy ops={sum(1 for o,_ in ops if o=='copy')} "
          f"data ops={sum(1 for o,_ in ops if o=='data')}")
    print("integrity SHA-256 match:", ok, "-> switch to B partition" if ok else "-> rollback A")
