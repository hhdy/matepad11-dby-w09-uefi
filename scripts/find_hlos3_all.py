import pathlib, struct, sys
sys.path.insert(0, '/mnt/d/workbuddy/2026-11-25-22-04-11/native_build/entry_diag')
import patch_dsdt_into_boot as pb
land = pb.land
base = pathlib.Path('/mnt/d/workbuddy/2026-11-25-22-04-11/native_build/entry_diag/Mu-dby_w09.r77-slate.img').read_bytes()
end = land.NATIVE_FD + land.FD_BYTES
outer = land.Volume(base[land.NATIVE_FD:end])
inner = land.unpack_guided(outer)
xref = {}
for line in open('/home/kerneldev/work/woa-native-build/matepad11-dby-w09-woa/.work/uefi-dby_w09-r70-pshold/Build/dby_w09Pkg/RELEASE_CLANGPDB/FV/Guid.xref'):
    parts = line.strip().split()
    if len(parts) == 2: xref[parts[0].lower()] = parts[1]

for g, f in inner.files.items():
    if b'HLOS 3' in f.data or b'Display Reserved' in f.data:
        print('INNER has HLOS 3 / Display Reserved:', g, xref.get(str(g), '?'), len(f.data))
# Also check outer Sec
for g, f in outer.files.items():
    if b'HLOS 3' in f.data:
        print('OUTER has HLOS 3:', g, len(f.data))
