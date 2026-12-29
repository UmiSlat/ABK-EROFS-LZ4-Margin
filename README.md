# EROFS LZ4 In-place Margin Fix

ABK 可选构建模块。针对受影响的内核，将 `LZ4_DECOMPRESS_INPLACE_MARGIN` 公式中的常数从 32 提高到 65，减少就地解压时覆盖尚未读取的压缩数据的风险。余量增大后，部分原本可就地解压的数据块可能需要额外缓冲区。

## 在 ABK 中使用

1. 在 ABK 构建模块配置中添加自定义仓库地址 `https://github.com/UmiSlat/ABK-EROFS-LZ4-Margin`。
2. 选中 **EROFS LZ4 In-place Margin Fix** 并重新构建内核。ABK 从仓库的 `main` 分支读取模块。
3. 在构建日志中搜索 `erofs_lz4_margin`。步骤数表示计划执行的操作数，实际改动以源码差异为准。

模块在编译前生效。ZIP 用于分发源码，不能直接刷入手机。取消勾选后使用干净源码重新构建即可移除本模块的影响。

## 兼容范围

支持 GKI、自定义源码和 OnePlus 构建入口，无需指定 Root 方案。需要支持声明式补丁包的 ABK 和 NyaSU SDK。两个文件必须都存在。

| 相对内核源码根目录的路径 | 识别的标准公式 |
| --- | --- |
| `fs/erofs/decompressor.c` | `(((srcsize) >> 8) + 32)` |
| `include/linux/lz4.h` | `(((compressedSize) >> 8) + 32)` |

两个位置同时定义时分别处理，避免头文件覆盖旧版回退宏。已是 `+ 65` 时跳过，保留行尾注释。第三步用相同文本做存在性检查，防止两个文件都没有识别到宏时静默成功。

SDK 按字面文本匹配，不解析 C 预处理条件。要求宏前缀为 `#define LZ4_DECOMPRESS_INPLACE_MARGIN`，且上表公式在对应文件中唯一。厂商若改动参数名、公式空格或宏前缀，可能匹配失败或漏掉某处定义。启用前请核对厂商源码，尤其是双定义和条件编译分支。

已用 Android Common Kernel 5.10、5.15、6.1、6.6、6.12、6.18 的两个目标文件验证补丁应用。不同内核的解码器实现有差异，是否需要启用取决于实际解码路径。未验证整机启动。

## 本地回归

在模块根目录执行 `python3 tests/check.py /path/to/NyaSU/sdk`，使用本地 NyaSU SDK 验证声明式步骤。ABK 构建时不执行测试脚本。

参考 [LZ4 上游修复](https://github.com/lz4/lz4/pull/2104) 和 [ABK #377](https://github.com/xingguangcuican6666/ABK/pull/377)。
