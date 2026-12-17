import pathlib, struct, sys
sys.path.insert(0, '/mnt/d/workbuddy/2026-11-25-22-04-11/native_build/entry_diag')
import patch_dsdt_into_boot as pb
land = pb.land
from uuid import UUID

base = pathlib.Path('/mnt/d/workbuddy/2026-11-25-22-04-11/native_build/entry_diag/Mu-dby_w09.r77-slate.img').read_bytes()
end = land.NATIVE_FD + land.FD_BYTES
outer = land.Volume(base[land.NATIVE_FD:end])
inner = land.unpack_guided(outer)
pat = struct.pack('<QQ', 0x8BF00000, 0x10100000)
for g, f in inner.files.items():
    if pat in f.data:
        print('INNER has (0x8BF00000, 0x10100000):', g, len(f.data))
# Also check what 5bd181db is
u = UUID('5bd181db-0487-4f1a-ae73-820e165611b4')
if u in inner.files:
    d = inner.files[u].data
    import re
    strs = [m.group(0).decode('ascii') for m in re.finditer(rb'[A-Za-z0-9_.\-/]{5,40}', d)]
    print('5bd181db strings:', strs[:20])
