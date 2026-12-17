import hashlib, pathlib, struct, sys
from uuid import UUID
sys.path.insert(0, '/mnt/d/workbuddy/2026-11-25-22-04-11/native_build/entry_diag')
import patch_dsdt_into_boot as pb
land = pb.land

base = pathlib.Path('/mnt/d/workbuddy/2026-11-25-22-04-11/native_build/entry_diag/Mu-dby_w09.r77-slate.img').read_bytes()
end = land.NATIVE_FD + land.FD_BYTES
outer = land.Volume(base[land.NATIVE_FD:end])
sec_guid = UUID('9AFFB503-E643-4141-8B90-17E8588B1D35')
r77_sec = outer.files[sec_guid]
r71_sec_bytes = pathlib.Path('/home/kerneldev/work/woa-native-build/matepad11-dby-w09-woa/.work/uefi-dby_w09-r71-3fb/Build/dby_w09Pkg/RELEASE_CLANGPDB/FV/Ffs/9AFFB503-E643-4141-8B90-17E8588B1D35Sec/9AFFB503-E643-4141-8B90-17E8588B1D35.ffs').read_bytes()

print(f'r77 Sec: offset={hex(r77_sec.offset)} len={len(r77_sec.data)} state={hex(r77_sec.data[23])}')
print(f'r71 Sec: len={len(r71_sec_bytes)} state={hex(r71_sec_bytes[23])}')
fv_img = outer.files[land.FV_IMAGE]
print(f'r77 FV_IMAGE: offset={hex(fv_img.offset)} len={len(fv_img.data)}')
print('r71 Sec has Display FB2:', b'Display FB2' in r71_sec_bytes)
print('r71 Sec has 0x9B000000 :', struct.pack('<QQ', 0x9B000000, 0x01000000) in r71_sec_bytes)
print('r71 Sec has 0x8BF00000/0x0F100000:', struct.pack('<QQ', 0x8BF00000, 0x0F100000) in r71_sec_bytes)
print('r71 Sec has 0x9C000000/0x02400000:', struct.pack('<QQ', 0x9C000000, 0x02400000) in r71_sec_bytes)

# Patch state byte to match r77
sec_buf = bytearray(r71_sec_bytes)
sec_buf[23] = r77_sec.data[23]
new_outer = outer.replace({sec_guid: bytes(sec_buf)})
res = bytearray(base)
res[land.NATIVE_FD:end] = new_outer.data
res[576:596] = land.boot_id(res)
out_path = pathlib.Path('Mu-dby_w09.r79-slate-3fb.img')
out_path.write_bytes(res)

# Round-trip verify!
rb = out_path.read_bytes()
assert rb[:576] == base[:576]
assert rb[596:land.NATIVE_FD] == base[596:land.NATIVE_FD]
assert rb[end:] == base[end:]
assert rb[576:596] == land.boot_id(rb)
rb_outer = land.Volume(rb[land.NATIVE_FD:end])
rb_inner = land.unpack_guided(rb_outer)
orig_inner = land.unpack_guided(outer)
assert rb_inner.data == orig_inner.data, 'INNER FV CHANGED!'
print('R79 VERIFIED: inner FV (all 100 DXE/ACPI/Logo modules) 100% BYTE-IDENTICAL to r77-slate.img!')
print('R79 SHA256:', hashlib.sha256(rb).hexdigest(), 'len:', len(rb))
