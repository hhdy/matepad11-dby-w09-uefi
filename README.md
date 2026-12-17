# 华为 MatePad 11 2021（DBY-W09 / SM8250）UEFI

本仓库收录华为 MatePad 11 2021（`DBY-W09`，高通骁龙 865 / SM8250 Kona，12 GB RAM，`NT36523` 2560×1600 @ 120 Hz）运行 **Windows 11 ARM64** 的最新实机验证 UEFI 镜像与 `Sec` 区域手术级补丁脚本。

配套驱动源码与发布包请见：[hhdy/matepad11-dby-w09-woa-drivers](https://github.com/hhdy/matepad11-dby-w09-woa-drivers)。

## 最新镜像

| 文件 | 大小 | SHA-256 | 说明 |
| :--- | :--- | :--- | :--- |
| `images/Mu-dby_w09.r79-slate-3fb.img` | 10,067,968 字节 | `1EAF64EE6F04A856F5D8E2CCBEF87EA3512236B1F572F4751F505C8888E7A84C` | 三缓冲非阻塞扫描输出（`Display FB2` `0x9B000000` / `0x01000000` `MEM_RES Reserv`） |

镜像同样已上传至 **[Releases](https://github.com/hhdy/matepad11-dby-w09-uefi/releases/tag/r79-slate-3fb)**，附带 `.sha256` 校验文件。

## `r79-slate-3fb` 主要改动

- 基于可稳定启动的 `Mu-dby_w09.r77-slate.img`，**仅**对外层 `Sec` 区域（`0x0..0xE000`）进行手术级补丁：新增显式 `Display FB2` 保留内存 `0x9B000000`（`0x01000000`），并相应缩小 `HLOS 3`。
- 完整保留内层 `FV_IMAGE` 与华为原厂 DTB，字节级未改动。
- 配合 `dby-gpu-v2`（`dbygpu.sys`）实现真正的三缓冲非阻塞扫描输出。

## 目录结构

- `images/` — 最新 `Mu-dby_w09.r79-slate-3fb.img` 与其 SHA-256 校验文件
- `scripts/` — 用于检查、比对、修补和重打包 `r78` / `r79` `Sec` 区域与启动 Logo 的 Python 脚本

## 参考项目

- [`Project-Silicium/Mu-Silicium`](https://github.com/Project-Silicium/Mu-Silicium) 与 [`Project-Silicium/Guides`](https://github.com/Project-Silicium/Guides)
- [`edk2-porting/edk2-msm`](https://github.com/edk2-porting/edk2-msm)、[`0xSelenicDove/edk2-msm-munch`](https://github.com/0xSelenicDove/edk2-msm-munch)
- [`Project-Aloha/mu_aloha_platforms`](https://github.com/Project-Aloha/mu_aloha_platforms)
- [`WQSQW/uefi-dby_w09`](https://github.com/WQSQW/uefi-dby_w09) — **本 UEFI 修改自该仓库**
- [`WQSQW/UniXNU-dby_w09`](https://github.com/WQSQW/UniXNU-dby_w09)

## 安全提醒

- 刷写任何 UEFI 镜像前，请务必备份当前 `boot` 分区，并确保可随时进入 Recovery / Fastboot 恢复。
- 刷写前请核对 `.sha256` 校验值。
- 仓库已排除原始 `boot` 分区备份（`backup_boot_pre_3fb.img`）、崩溃转储（`.dmp`）、运行日志和凭据文件。
