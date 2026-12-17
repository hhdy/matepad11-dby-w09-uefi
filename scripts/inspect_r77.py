import pathlib, sys
sys.path.insert(0, '/mnt/d/workbuddy/2026-11-25-22-04-11/native_build/entry_diag')
import patch_dsdt_into_boot as pb
land = pb.land
base = pathlib.Path('/mnt/d/workbuddy/2026-11-25-22-04-11/native_build/entry_diag/Mu-dby_w09.r77-slate.img').read_bytes()
end = land.NATIVE_FD + land.FD_BYTES
outer = land.Volume(base[land.NATIVE_FD:end])
print('Outer FV files:')
for g, f in outer.files.items():
    print(' ', g, len(f.data))
# Check if Sec in r70-pshold matches Sec in r77-slate!
r70_sec = pathlib.Path('/home/kerneldev/work/woa-native-build/matepad11-dby-w09-woa/.work/uefi-dby_w09-r70-pshold/Build/dby_w09Pkg/RELEASE_CLANGPDB/FV/Ffs/9AFFB503-E643-4141-8B90-17E8588B1D35Sec/9AFFB503-E643-4141-8B90-17E8588B1D35.ffs').read_bytes()
from uuid import UUID
sec_g = UUID('9AFFB503-E643-4141-8B90-17E8588B1D35')
if sec_g in outer.files:
    s77 = outer.files[sec_g].data
    print('r77 Sec len=', len(s77), 'r70 Sec len=', len(r70_sec))
    print('  0x9C000000 in r77 Sec:', b'\x00\x00\x00\x9c\x00\x00\x00\x00' in s77)
    print('  0x8BF00000 in r77 Sec:', b'\x00\x00\xf0\x8b\x00\x00\x00\x00' in s77)
    # Check if MemoryMap is in Sec or in inner FV!
inner = land.unpack_guided(outer)
print('Inner FV files with 0x9C000000 or 0x8BF00000:')
for g, f in inner.files.items():
    if b'\x00\x00\xf0\x8b\x00\x00\x00\x00' in f.data:
        print('  INNER:', g, len(f.data))
