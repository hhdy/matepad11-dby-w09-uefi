import pathlib, sys
sys.path.insert(0, '/mnt/d/workbuddy/2026-11-25-22-04-11/native_build/entry_diag')
import patch_dsdt_into_boot as pb
land = pb.land
xref = {}
for line in open('/home/kerneldev/work/woa-native-build/matepad11-dby-w09-woa/.work/uefi-dby_w09-r70-pshold/Build/dby_w09Pkg/RELEASE_CLANGPDB/FV/Guid.xref'):
    parts = line.strip().split()
    if len(parts) == 2:
        xref[parts[0].lower()] = parts[1]

a = pathlib.Path('/mnt/d/workbuddy/2026-11-25-22-04-11/native_build/entry_diag/Mu-dby_w09.r77-slate.img').read_bytes()
b = pathlib.Path('/mnt/d/workbuddy/2026-11-25-22-04-11/native_build/uefi_3fb_out/Mu-dby_w09-r71-3fb.img').read_bytes()
end = land.NATIVE_FD + land.FD_BYTES
oa = land.Volume(a[land.NATIVE_FD:end])
ob = land.Volume(b[land.NATIVE_FD:end])
ia = land.unpack_guided(oa)
ib = land.unpack_guided(ob)
print('r77 inner count:', len(ia.files), 'r71-3fb inner count:', len(ib.files))
only_a = set(ia.files) - set(ib.files)
only_b = set(ib.files) - set(ia.files)
print('ONLY in r77:', [(str(g), xref.get(str(g), '?')) for g in only_a])
print('ONLY in r71-3fb:', [(str(g), xref.get(str(g), '?')) for g in only_b])
diff = [g for g in set(ia.files) & set(ib.files) if ia.files[g].data != ib.files[g].data]
print(f'Different in both ({len(diff)}):')
for g in sorted(diff, key=lambda x: str(x)):
    print(f'  {str(g)} {xref.get(str(g), "?"):35s} r77={len(ia.files[g].data):6d} r71={len(ib.files[g].data):6d}')
