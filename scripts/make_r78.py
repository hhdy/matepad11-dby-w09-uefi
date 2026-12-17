import hashlib, pathlib, struct, sys
sys.path.insert(0, '/mnt/d/workbuddy/2026-11-25-22-04-11/native_build/entry_diag')
import patch_dsdt_into_boot as pb
land = pb.land
from uuid import UUID

base = pathlib.Path('/mnt/d/workbuddy/2026-11-25-22-04-11/native_build/entry_diag/Mu-dby_w09.r77-slate.img').read_bytes()
end = land.NATIVE_FD + land.FD_BYTES
outer = land.Volume(base[land.NATIVE_FD:end])
inner = land.unpack_guided(outer)
logo_ffs = inner.files[UUID('7bb28b99-61bb-11d5-9a5d-0090273fc14d')].data
print('r77 logo_ffs[0:64]:', logo_ffs[:64].hex())
# Find absolute offset of HLOS3 (0x8BF00000, 0x10100000) in base
pat = struct.pack('<QQ', 0x8BF00000, 0x10100000)
hits = []
pos = 0
while True:
    p = base.find(pat, pos)
    if p < 0: break
    hits.append(p)
    pos = p + 1
print('HLOS3 pattern in r77-slate.img:', [hex(h) for h in hits])
assert len(hits) == 1
off = hits[0]
# Verify it is inside outer FV Sec
assert land.NATIVE_FD <= off < land.NATIVE_FD + 0x10000
res = bytearray(base)
# Change HLOS 3 length from 0x10100000 to 0x0F100000 (byte off+11: 0x10 -> 0x0F)
assert res[off+8:off+16] == struct.pack('<Q', 0x10100000)
res[off+8:off+16] = struct.pack('<Q', 0x0F100000)
# Recompute Android bootimg v2 boot_id
res[576:596] = land.boot_id(res)
out_path = pathlib.Path('Mu-dby_w09.r78-slate-3fb.img')
out_path.write_bytes(res)
# Diff check vs r77-slate.img
diffs = [i for i in range(len(base)) if base[i] != res[i]]
print('Total bytes changed vs r77-slate.img:', len(diffs), '(expected <= 21: 1 byte in HLOS3 + <=20 bytes in boot_id)')
print('Changed offsets:', [hex(d) for d in diffs])
print('r78 len:', len(res), 'SHA256:', hashlib.sha256(res).hexdigest())
