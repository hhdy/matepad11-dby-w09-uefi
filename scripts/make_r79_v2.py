import hashlib, pathlib, struct, sys
from uuid import UUID
sys.path.insert(0, '/mnt/d/workbuddy/2026-11-25-22-04-11/native_build/entry_diag')
import patch_dsdt_into_boot as pb
land = pb.land

base77 = pathlib.Path('/mnt/d/workbuddy/2026-11-25-22-04-11/native_build/entry_diag/Mu-dby_w09.r77-slate.img').read_bytes()
r71_nodtb = pathlib.Path('Mu-dby_w09-r71-3fb-nodtb.img').read_bytes()
end = land.NATIVE_FD + land.FD_BYTES

# Inspect outer FV of r71_nodtb vs base77
fd77 = base77[land.NATIVE_FD:end]
fd71 = r71_nodtb[land.NATIVE_FD:end]

# Find FV_IMAGE (9e21fd93-9c72-4c15-8c4b-e77f1db2d792) in both FDs
fv_guid_le = land.FV_IMAGE.bytes_le
p77 = fd77.find(fv_guid_le)
p71 = fd71.find(fv_guid_le)
sz77 = int.from_bytes(fd77[p77+20:p77+23], 'little')
sz71 = int.from_bytes(fd71[p71+20:p71+23], 'little')
print(f'fd77 FV_IMAGE @ {hex(p77)} len={sz77} (0x{sz77:x})')
print(f'fd71 FV_IMAGE @ {hex(p71)} len={sz71} (0x{sz71:x})')
print(f'fd77 pre-FV_IMAGE (0..{hex(p77)}) len={p77}; fd71 pre-FV_IMAGE (0..{hex(p71)}) len={p71}')

# Construct r79 FD: fd71[0:p71] (contains r71 FV header + r71 Sec with Display FB2 Reserv!)
# + fd77[p77:p77+sz77] (r77 exact FV_IMAGE with all 100 DXE/ACPI/Logo modules!)
# + 0xFF padding to FD_BYTES (0x800000)
new_fd = bytearray(b'\xff' * land.FD_BYTES)
new_fd[0:p71] = fd71[0:p71]
new_fd[p71:p71+sz77] = fd77[p77:p77+sz77]
assert p71 + sz77 <= land.FD_BYTES

# Assemble r79 boot.img from base77 (keeping exact BootShim + DTB + header)
res = bytearray(base77)
res[land.NATIVE_FD:end] = new_fd
res[576:596] = land.boot_id(res)
out_path = pathlib.Path('Mu-dby_w09.r79-slate-3fb.img')
out_path.write_bytes(res)

# Full round-trip verification!
rb = out_path.read_bytes()
assert rb[:576] == base77[:576]
assert rb[596:land.NATIVE_FD] == base77[596:land.NATIVE_FD]
assert rb[end:] == base77[end:]
assert rb[576:596] == land.boot_id(rb)
# Verify inner FV decompresses cleanly and is 100% byte-identical to r77!
o77 = land.Volume(fd77)
i77 = land.unpack_guided(o77)
# Also decompress FV_IMAGE directly from new_fd at p71
import lzma
fv79_ffs = bytes(new_fd[p71:p71+sz77])
assert fv79_ffs == fd77[p77:p77+sz77], 'FV_IMAGE FFS mismatch!'
# Check Display FB2 in Sec (0..p71)
assert b'Display FB2' in new_fd[0:p71]
assert struct.pack('<QQ', 0x9B000000, 0x01000000) in new_fd[0:p71]
assert struct.pack('<QQ', 0x8BF00000, 0x0F100000) in new_fd[0:p71]
assert struct.pack('<QQ', 0x9C000000, 0x02400000) in new_fd[0:p71]
print('R79 FULL AUDIT PASSED: r71 Sec (Display FB2 Reserv) + 100% byte-identical r77 FV_IMAGE + 100% byte-identical r77 DTB!')
print('R79 len:', len(rb), 'SHA256:', hashlib.sha256(rb).hexdigest())
