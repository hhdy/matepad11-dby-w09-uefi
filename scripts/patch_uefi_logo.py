#!/usr/bin/env python3
import os
import shutil
import struct

ROOT = "/home/kerneldev/work/woa-native-build/matepad11-dby-w09-woa/.work/uefi-dby_w09"

# 1. Rotate BootLogo.bmp 90 deg CW: dst(px, py) = src(py, H - 1 - px)
#    (matches physical 1600x2560 panel held in MatePad 11 normal landscape = Windows ROTATE270)
logo_path = os.path.join(ROOT, "Silicon/Silicium/SiliciumPkg/Include/Resources/BootLogo.bmp")
orig_path = logo_path + ".orig"
if not os.path.exists(orig_path):
    shutil.copy2(logo_path, orig_path)

try:
    from PIL import Image
    im = Image.open(orig_path).convert("RGB")
    w, h = im.size
    out = Image.new("RGB", (h, w))
    src_px = im.load()
    dst_px = out.load()
    for py in range(w):
        for px in range(h):
            dst_px[px, py] = src_px[py, h - 1 - px]
    out.save(logo_path, format="BMP")
    print(f"LOGO_ROTATED_PIL: {w}x{h} -> {out.size[0]}x{out.size[1]} RGB BMP")
except ImportError:
    # Pure Python 8-bit/24-bit BMP rotator fallback
    with open(orig_path, "rb") as f:
        data = f.read()
    bfOffBits = struct.unpack_from("<I", data, 10)[0]
    biWidth, biHeight = struct.unpack_from("<ii", data, 18)
    biBitCount = struct.unpack_from("<H", data, 28)[0]
    top_down = biHeight < 0
    h = abs(biHeight)
    w = biWidth
    palette = []
    if biBitCount == 8:
        pal_off = 14 + struct.unpack_from("<I", data, 14)[0]
        for i in range(256):
            b, g, r, _ = struct.unpack_from("<BBBB", data, pal_off + i * 4)
            palette.append((b, g, r))
    src_stride = ((w * (biBitCount // 8) + 3) // 4) * 4
    def get_bgr(x, y):
        row = y if top_down else (h - 1 - y)
        off = bfOffBits + row * src_stride
        if biBitCount == 8:
            return palette[data[off + x]]
        else:
            return (data[off + x * 3], data[off + x * 3 + 1], data[off + x * 3 + 2])
    nw, nh = h, w
    dst_stride = ((nw * 3 + 3) // 4) * 4
    img_bytes = bytearray(dst_stride * nh)
    for py in range(nh):
        out_row = (nh - 1 - py) * dst_stride
        for px in range(nw):
            b, g, r = get_bgr(py, h - 1 - px)
            img_bytes[out_row + px * 3] = b
            img_bytes[out_row + px * 3 + 1] = g
            img_bytes[out_row + px * 3 + 2] = r
    file_size = 54 + len(img_bytes)
    hdr = struct.pack("<2sIHHI", b"BM", file_size, 0, 0, 54)
    dib = struct.pack("<IIIHHIIIIII", 40, nw, nh, 1, 24, 0, len(img_bytes), 2835, 2835, 0, 0)
    with open(logo_path, "wb") as f:
        f.write(hdr + dib + img_bytes)
    print(f"LOGO_ROTATED_RAW: {w}x{h} ({biBitCount}bpp) -> {nw}x{nh} 24bpp BMP")

# 2. Patch SimpleFb.c: FB_ROT_DIR = 0 so GOP FrameBufferBase = real physical 0x9C000000 (1600x2560)
#    allowing Windows winload.efi / BasicDisplay / Recovery / BSOD to draw directly on screen.
sfb_path = os.path.join(ROOT, "Silicon/Silicium/SiliciumPkg/Drivers/SimpleFbDxe/SimpleFb.c")
with open(sfb_path, "r", encoding="utf-8") as f:
    sfb = f.read()

if "#define FB_ROT_DIR  90" in sfb:
    sfb = sfb.replace("#define FB_ROT_DIR  90", "#define FB_ROT_DIR  0", 1)

old_flush = """      case EfiBltVideoFill:
      case EfiBltBufferToVideo:
      case EfiBltVideoToVideo:
        RotateFlush (DestinationX, DestinationY, Width, Height);
        break;"""
new_flush = """      case EfiBltVideoFill:
      case EfiBltBufferToVideo:
      case EfiBltVideoToVideo:
#if (FB_ROT_DIR == 90) || (FB_ROT_DIR == 270)
        RotateFlush (DestinationX, DestinationY, Width, Height);
#else
        if (Height > 0 && DestinationY < mPanelH) {
          UINTN FlushH = (DestinationY + Height > mPanelH) ? (mPanelH - DestinationY) : Height;
          WriteBackInvalidateDataCacheRange (mPhysFb + (UINTN)DestinationY * mPanelW * mBpp, FlushH * mPanelW * mBpp);
        }
#endif
        break;"""
if old_flush in sfb:
    sfb = sfb.replace(old_flush, new_flush, 1)

old_init = """  // Allocate Memory（逻辑缓冲）
  mLogicalFb = AllocatePool (mLogicSize);
  if (mLogicalFb == NULL) {
    DEBUG ((EFI_D_ERROR, "SimpleFbDxe: failed to allocate %u B for logical buffer\\n", (UINTN)mLogicSize));
    return EFI_OUT_OF_RESOURCES;
  }

  ZeroMem (mLogicalFb, mLogicSize);

  DEBUG ((
    EFI_D_ERROR,
    "SimpleFbDxe: physical %ux%u bpp %u  rot %d scale %u -> logical %ux%u (buf %u B)\\n",
    (UINTN)mPanelW,
    (UINTN)mPanelH,
    (UINTN)ColorDepth,
    (UINTN)FB_ROT_DIR,
    (UINTN)mScale,
    (UINTN)mLogW,
    (UINTN)mLogH,
    (UINTN)mLogicSize
    ));

  // Allocate Memory
  Status = AllocateGopMemory ();
  if (EFI_ERROR (Status)) {
    goto cleanup;
  }

  // Set Frame Buffer Mode Details（逻辑几何）
  Status = SetFrameBufferModeDetails ((EFI_PHYSICAL_ADDRESS)(UINTN)mLogicalFb, mLogW, mLogH, ColorDepth);
  if (EFI_ERROR (Status)) {
    goto cleanup;
  }

  // Create Frame Buffer Config（配置在逻辑缓冲上）
  Status = CreateFrameBufferConfig ((EFI_PHYSICAL_ADDRESS)(UINTN)mLogicalFb);
  if (EFI_ERROR (Status)) {
    goto cleanup;
  }

  // 清屏：逻辑缓冲与物理缓冲都清黑（物理那块是 ABL 留下的脏数据）
  ZeroMem (mLogicalFb, mLogicSize);
  ZeroMem ((VOID *)mPhysFb, (UINTN)mPanelW * mPanelH * mBpp);
  WriteBackInvalidateDataCacheRange ((VOID *)mPhysFb, (UINTN)mPanelW * mPanelH * mBpp);"""

new_init = """#if (FB_ROT_DIR == 90) || (FB_ROT_DIR == 270)
  // Allocate Memory（逻辑缓冲）
  mLogicalFb = AllocatePool (mLogicSize);
  if (mLogicalFb == NULL) {
    DEBUG ((EFI_D_ERROR, "SimpleFbDxe: failed to allocate %u B for logical buffer\\n", (UINTN)mLogicSize));
    return EFI_OUT_OF_RESOURCES;
  }
  ZeroMem (mLogicalFb, mLogicSize);
#else
  mLogicalFb = NULL;
#endif

  DEBUG ((
    EFI_D_ERROR,
    "SimpleFbDxe: physical %ux%u bpp %u  rot %d scale %u -> logical %ux%u (buf %u B)\\n",
    (UINTN)mPanelW,
    (UINTN)mPanelH,
    (UINTN)ColorDepth,
    (UINTN)FB_ROT_DIR,
    (UINTN)mScale,
    (UINTN)mLogW,
    (UINTN)mLogH,
    (UINTN)mLogicSize
    ));

  // Allocate Memory
  Status = AllocateGopMemory ();
  if (EFI_ERROR (Status)) {
    goto cleanup;
  }

#if (FB_ROT_DIR == 90) || (FB_ROT_DIR == 270)
  Status = SetFrameBufferModeDetails ((EFI_PHYSICAL_ADDRESS)(UINTN)mLogicalFb, mLogW, mLogH, ColorDepth);
  if (EFI_ERROR (Status)) {
    goto cleanup;
  }
  Status = CreateFrameBufferConfig ((EFI_PHYSICAL_ADDRESS)(UINTN)mLogicalFb);
  if (EFI_ERROR (Status)) {
    goto cleanup;
  }
  ZeroMem (mLogicalFb, mLogicSize);
#else
  // Direct physical framebuffer (0x9C000000, 1600x2560): Windows winload/BasicDisplay/BSOD draws directly to screen
  Status = SetFrameBufferModeDetails (BaseAddress, mPanelW, mPanelH, ColorDepth);
  if (EFI_ERROR (Status)) {
    goto cleanup;
  }
  Status = CreateFrameBufferConfig (BaseAddress);
  if (EFI_ERROR (Status)) {
    goto cleanup;
  }
#endif

  // 清屏：物理缓冲清黑
  ZeroMem ((VOID *)mPhysFb, (UINTN)mPanelW * mPanelH * mBpp);
  WriteBackInvalidateDataCacheRange ((VOID *)mPhysFb, (UINTN)mPanelW * mPanelH * mBpp);"""

if old_init in sfb:
    sfb = sfb.replace(old_init, new_init, 1)

# Silence unused RotateFlush warning when FB_ROT_DIR == 0
if "RotateFlush (" in sfb and "#if (FB_ROT_DIR == 90) || (FB_ROT_DIR == 270)\nSTATIC\nVOID\nRotateFlush" not in sfb:
    sfb = sfb.replace("STATIC\nVOID\nRotateFlush (", "#if (FB_ROT_DIR == 90) || (FB_ROT_DIR == 270)\nSTATIC\nVOID\nRotateFlush (", 1)
    sfb = sfb.replace("\nEFI_STATUS\nFrameBufferGopBlt (", "\n#endif\n\nEFI_STATUS\nFrameBufferGopBlt (", 1)

with open(sfb_path, "w", encoding="utf-8") as f:
    f.write(sfb)
print("SIMPLEFB_PATCHED_OK")

# 3. Patch BootGraphicsResourceTableDxe.c: BGRT Status bits[2:1] = 01 (90 deg CW orientation offset)
bgrt_path = os.path.join(ROOT, "Mu_Basecore/MdeModulePkg/Universal/Acpi/BootGraphicsResourceTableDxe/BootGraphicsResourceTableDxe.c")
with open(bgrt_path, "r", encoding="utf-8") as f:
    bgrt = f.read()

old_bgrt = "    mBootGraphicsResourceTableTemplate.Status = EFI_ACPI_5_0_BGRT_STATUS_VALID;"
new_bgrt = "    mBootGraphicsResourceTableTemplate.Status = EFI_ACPI_5_0_BGRT_STATUS_VALID | (1u << 1); // 90 deg CW landscape offset"
if old_bgrt in bgrt:
    bgrt = bgrt.replace(old_bgrt, new_bgrt, 1)
    with open(bgrt_path, "w", encoding="utf-8") as f:
        f.write(bgrt)
    print("BGRT_PATCHED_OK")
elif new_bgrt in bgrt:
    print("BGRT_ALREADY_PATCHED")
else:
    raise RuntimeError("BGRT target line not found")
