import pathlib, struct, sys
sys.path.insert(0, '/mnt/d/workbuddy/2026-11-25-22-04-11/native_build/entry_diag')
import patch_dsdt_into_boot as pb
land = pb.land
from uuid import UUID

base = pathlib.Path('/mnt/d/workbuddy/2026-11-25-22-04-11/native_build/entry_diag/Mu-dby_w09.r77-slate.img').read_bytes()
end = land.NATIVE_FD + land.FD_BYTES
outer = land.Volume(base[land.NATIVE_FD:end])
sec = outer.files[UUID('9AFFB503-E643-4141-8B90-17E8588B1D35')].data
pat = struct.pack('<QQ', 0x8BF00000, 0x10100000)
pos = sec.find(pat)
print('Sec len:', len(sec), 'HLOS3 (0x8BF00000, 0x10100000) @', hex(pos), 'count=', sec.count(pat))
print('Sec FFS hdr[0:24]:', sec[:24].hex())
print('  hdr_csum:', hex(sec[16]), 'file_csum:', hex(sec[17]), 'type:', hex(sec[18]), 'attr:', hex(sec[19]), 'state:', hex(sec[23]))

# Also inspect BootLogo.bmp in r77
inner = land.unpack_guided(outer)
logo_ffs = inner.files[UUID('7bb28b99-61bb-11d5-9a5d-0090273fc14d')].data
bm = logo_ffs.find(b'BM')
bmp = logo_ffs[bm:]
fsize, _, offbits, biSize, w, h, planes, bpp = struct.unpack('<IHHIiiHH', bmp[2:30])
print(f'r77 BootLogo.bmp: bm@{bm}, fsize={fsize}, offbits={offbits}, {w}x{h}, {bpp}bpp')
open('r77_logo.bmp', 'wb').write(bmp[:fsize])
