# 图片转PDF转换器

一个功能强大的图片转PDF批量转换工具，支持多种图片格式，提供详细的日志记录和错误处理。

## 项目特性

- ✅ **批量转换**: 支持批量转换整个目录下的图片文件
- ✅ **多种格式**: 支持 JPG, PNG, GIF, BMP, TIFF, WebP 等常见图片格式
- ✅ **智能处理**: 自动处理透明背景和索引颜色模式
- ✅ **详细日志**: 提供多级别日志记录，支持文件日志
- ✅ **性能监控**: 记录转换时间和性能统计
- ✅ **错误处理**: 完善的错误处理和异常捕获
- ✅ **配置灵活**: 支持命令行参数和配置文件

## 项目结构

```
convert_imags_to_pdf/
├── convert_images_to_pdf.py    # 主转换脚本（面向对象设计）
├── convert_pdf_simple.py        # 简化版本脚本
├── convert_images_to_pdf.sh     # Bash脚本版本
├── config.py                    # 项目配置文件
├── README.md                    # 项目文档
└── readme.txt                   # 使用说明
```

## 安装依赖

```bash
# 安装Python依赖
pip install Pillow

# 或者使用requirements.txt（可选）
# pip install -r requirements.txt
```

## 使用方法

### 1. 使用主转换脚本（推荐）

```bash
# 基本用法（使用默认目录）
python3 convert_images_to_pdf.py

# 指定图片目录
python3 convert_images_to_pdf.py --image-dir /path/to/images

# 指定输出目录
python3 convert_images_to_pdf.py --image-dir /path/to/images --output-dir /path/to/output

# 覆盖已存在的文件
python3 convert_images_to_pdf.py --overwrite

# 启用详细日志
python3 convert_images_to_pdf.py --log-level DEBUG

# 保存日志到文件
python3 convert_images_to_pdf.py --log-file /path/to/conversion.log

# 完整示例
python3 convert_images_to_pdf.py --image-dir /path/to/images --output-dir /path/to/output --overwrite --log-level INFO --log-file /path/to/conversion.log
```

### 2. 使用简化版本

```bash
# 基本用法
python3 convert_pdf_simple.py

# 带参数使用
python3 convert_pdf_simple.py --image-dir /path/to/images --overwrite --log-level DEBUG
```

### 3. 使用Bash脚本

```bash
# 直接运行
./convert_images_to_pdf.sh

# 或指定目录
IMAGE_DIR="/path/to/images" OUTPUT_DIR="/path/to/output" ./convert_images_to_pdf.sh
```

## 命令行参数

### 主转换脚本 (`convert_images_to_pdf.py`)

| 参数 | 默认值 | 描述 |
|------|--------|------|
| `--image-dir` | `/home/wmh/Documents/证件` | 图片目录路径 |
| `--output-dir` | `图片目录/pdf_output` | 输出目录路径 |
| `--overwrite` | `False` | 覆盖已存在的PDF文件 |
| `--log-level` | `INFO` | 日志级别 (DEBUG/INFO/WARNING/ERROR/CRITICAL) |
| `--log-file` | `None` | 日志文件路径 |

### 简化版本 (`convert_pdf_simple.py`)

参数与主转换脚本相同。

## 日志系统

### 日志级别

- **DEBUG**: 详细调试信息，包括文件大小、图片格式等
- **INFO**: 常规操作信息，如转换开始、完成等
- **WARNING**: 警告信息，如文件已存在等
- **ERROR**: 错误信息，如转换失败等
- **CRITICAL**: 严重错误，如依赖缺失等

### 日志格式

```
2024-03-14 10:30:25 - ImageToPDFConverter - INFO - 开始转换: image1.jpg → image1.pdf
2024-03-14 10:30:26 - ImageToPDFConverter - DEBUG - 图片文件大小: 1,234,567 字节
2024-03-14 10:30:27 - ImageToPDFConverter - INFO - 转换完成: image1.pdf (89,123 字节)
```

## 支持的图片格式

- JPEG (.jpg, .jpeg)
- PNG (.png)
- GIF (.gif)
- BMP (.bmp)
- TIFF (.tiff, .tif)
- WebP (.webp)

## 错误处理

程序会捕获并记录以下类型的错误：

- 依赖库缺失
- 目录不存在或权限不足
- 图片文件损坏或格式不支持
- 转换过程中的异常

## 性能优化

- 使用路径对象而非字符串操作
- 延迟导入PIL库避免导入冲突
- 批量处理减少内存占用
- 支持大文件处理（最大10MB日志文件）

## 发布准备

### 版本信息
- 当前版本: 1.0.0
- Python版本: 3.6+
- 依赖: Pillow

### 发布检查清单

- [x] 代码功能完整
- [x] 错误处理完善
- [x] 日志系统完备
- [x] 文档齐全
- [x] 依赖明确
- [x] 测试通过

## 常见问题

### Q: 转换失败，提示缺少PIL库？
A: 安装Pillow库: `pip install Pillow`

### Q: 透明背景的PNG图片转换后背景变黑？
A: 程序会自动将透明背景转换为白色背景，这是PDF格式的要求。

### Q: 如何查看详细的转换过程？
A: 使用 `--log-level DEBUG` 参数启用调试日志。

### Q: 转换后的PDF文件太大？
A: 可以调整分辨率参数（当前为300 DPI）。

## 许可证

本项目仅供学习和个人使用。

## 更新日志

### v1.0.0 (2024-03-14)
- 初始版本发布
- 添加完整的日志系统
- 支持多种图片格式
- 完善错误处理机制
- 添加性能监控功能