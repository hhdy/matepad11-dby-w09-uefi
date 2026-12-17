import hashlib, lzma, struct
a = open('backup_boot_pre_3fb.img','rb').read()
b = open('Mu-dby_w09-r71-3fb-nodtb.img','rb').read()
def calc_id(img):
    ksize, _, rsize, _, ssize = struct.unpack('<5I', img[8:28])
    rdsize = struct.unpack('<I', img[1636:1640])[0]
    dsize = struct.unpack('<I', img[1648:1652])[0]
    def p(n): return ((n + 4095) // 4096) * 4096
    off = 4096
    k = img[off:off+ksize]; off += p(ksize)
    r = img[off:off+rsize]; off += p(rsize)
    s = img[off:off+ssize]; off += p(ssize)
    rd = img[off:off+rdsize]; off += p(rdsize)
    dt = img[off:off+dsize]
    h = hashlib.sha1()
    for blob in (k, r, s, rd, dt):
        h.update(blob)
        h.update(struct.pack('<I', len(blob)))
    return h.digest()

out = bytearray(a[:0x99a000])
out[0x1000:0x803000] = b[0x1000:0x803000]
out[576:596] = calc_id(bytes(out))
open('Mu-dby_w09-r71-3fb.img','wb').write(out)

# Full binary audit
rc = lzma.decompress(bytes(out[0x1000+0xe0f0:0x802000]), format=lzma.FORMAT_ALONE)
for name in ('DSDT','SSDT','APIC','DBG2','FACP','GTDT','PPTT'):
    orig = open(f'orig_acpi/{name}.aml','rb').read()
    pos = rc.find(orig)
    print(f'  {name:4s}: len={len(orig):6d} found_exact={pos>=0} (at {hex(pos) if pos>=0 else None})')
print('  Display FB2 in kernel:', b'Display FB2' in out[0x1000:0x1000+0xe0f0])
print('  0x9B000000 in kernel :', struct.pack('<Q', 0x9B000000) in out[0x1000:0x1000+0xe0f0])
print('  dtb_size             :', hex(struct.unpack('<I', out[1648:1652])[0]))
print('  OUT len              :', len(out))
print('  OUT SHA256           :', hashlib.sha256(out).hexdigest())
