r71 = '/home/kerneldev/work/woa-native-build/matepad11-dby-w09-woa/.work/uefi-dby_w09-r71-3fb'
mm = r71 + '/Platforms/Huawei/dby_w09Pkg/Library/MemoryMapLib/MemoryMapLib.c'
s = open(mm).read()
old = '  {"HLOS 3",            0x8BF00000, 0x10100000, AddMem, SYS_MEM, SYS_MEM_CAP, Conv,   WRITE_BACK_XN},'
new = '  {"HLOS 3",            0x8BF00000, 0x0F100000, AddMem, SYS_MEM, SYS_MEM_CAP, Conv,   WRITE_BACK_XN},\n  {"Display FB2",       0x9B000000, 0x01000000, AddMem, MEM_RES, SYS_MEM_CAP, Reserv, WRITE_THROUGH_XN},'
assert old in s, 'HLOS 3 line not found'
open(mm, 'w').write(s.replace(old, new, 1))
print('MemoryMapLib.c patched OK')

bg = r71 + '/Mu_Basecore/MdeModulePkg/Universal/Acpi/BootGraphicsResourceTableDxe/BootGraphicsResourceTableDxe.c'
sb = open(bg).read()
needle = 'mBootGraphicsResourceTableTemplate.Status = (UINT8)(mBootGraphicsResourceTableTemplate.Status | EFI_ACPI_5_0_BGRT_STATUS_VALID);'
repl = 'mBootGraphicsResourceTableTemplate.Status = (UINT8)(EFI_ACPI_5_0_BGRT_STATUS_VALID | (3u << 1));'
if needle in sb:
    open(bg, 'w').write(sb.replace(needle, repl, 1))
    print('BGRT patched (0x07 = 270 deg) OK')
else:
    for i, l in enumerate(sb.splitlines(), 1):
        if 'Status' in l and ('BGRT' in l or 'Template' in l):
            print(f'  line {i}: {l}')
    raise SystemExit('BGRT needle not found')
