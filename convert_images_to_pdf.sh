#!/bin/bash

# 图片转PDF脚本
# 将指定目录下的所有图片文件转换为PDF格式

# 设置目录
IMAGE_DIR="/home/wmh/Documents/证件"
OUTPUT_DIR="${IMAGE_DIR}/pdf_output"

# 支持的图片格式
SUPPORTED_FORMATS="jpg jpeg png gif bmp tiff tif webp"

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 日志函数
log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# 检查依赖
check_dependencies() {
    local missing_deps=()
    
    # 检查ImageMagick
    if ! command -v convert &> /dev/null && ! command -v magick &> /dev/null; then
        missing_deps+=("ImageMagick")
    fi
    
    # 检查Python PIL
    if ! python3 -c "from PIL import Image" &> /dev/null; then
        missing_deps+=("Python PIL/Pillow")
    fi
    
    if [ ${#missing_deps[@]} -gt 0 ]; then
        log_error "缺少必要的依赖: ${missing_deps[*]}"
        log_info "尝试安装依赖..."
        
        # 尝试安装ImageMagick
        if [[ " ${missing_deps[*]} " =~ "ImageMagick" ]]; then
            if command -v apt-get &> /dev/null; then
                sudo apt-get update && sudo apt-get install -y imagemagick
            elif command -v yum &> /dev/null; then
                sudo yum install -y ImageMagick
            elif command -v brew &> /dev/null; then
                brew install imagemagick
            else
                log_error "无法自动安装ImageMagick，请手动安装"
                return 1
            fi
        fi
        
        # 尝试安装Python PIL
        if [[ " ${missing_deps[*]} " =~ "Python PIL/Pillow" ]]; then
            pip3 install Pillow
        fi
        
        # 再次检查
        missing_deps=()
        if ! command -v convert &> /dev/null && ! command -v magick &> /dev/null; then
            missing_deps+=("ImageMagick")
        fi
        if ! python3 -c "from PIL import Image" &> /dev/null; then
            missing_deps+=("Python PIL/Pillow")
        fi
        
        if [ ${#missing_deps[@]} -gt 0 ]; then
            log_error "依赖安装失败，请手动安装: ${missing_deps[*]}"
            return 1
        fi
    fi
    
    log_success "所有依赖已满足"
    return 0
}

# 创建输出目录
create_output_dir() {
    if [ ! -d "$OUTPUT_DIR" ]; then
        log_info "创建输出目录: $OUTPUT_DIR"
        mkdir -p "$OUTPUT_DIR"
    fi
}

# 使用ImageMagick转换图片为PDF
convert_with_imagemagick() {
    local input_file="$1"
    local output_file="$2"
    
    # 尝试使用convert或magick命令
    if command -v convert &> /dev/null; then
        convert "$input_file" "$output_file"
    elif command -v magick &> /dev/null; then
        magick "$input_file" "$output_file"
    else
        return 1
    fi
    
    return $?
}

# 使用Python PIL转换图片为PDF
convert_with_python() {
    local input_file="$1"
    local output_file="$2"
    
    python3 -c "
from PIL import Image
import sys

input_file = sys.argv[1]
output_file = sys.argv[2]

try:
    # 打开图片
    img = Image.open(input_file)
    
    # 转换为RGB模式（PDF需要）
    if img.mode in ('RGBA', 'LA', 'P'):
        # 创建白色背景
        background = Image.new('RGB', img.size, (255, 255, 255))
        if img.mode == 'P':
            img = img.convert('RGBA')
        background.paste(img, mask=img.split()[-1] if img.mode == 'RGBA' else None)
        img = background
    elif img.mode != 'RGB':
        img = img.convert('RGB')
    
    # 保存为PDF
    img.save(output_file, 'PDF', resolution=300.0)
    print(f'转换成功: {input_file} -> {output_file}')
    sys.exit(0)
except Exception as e:
    print(f'转换失败: {e}')
    sys.exit(1)
" "$input_file" "$output_file"
    
    return $?
}

# 转换单个图片文件
convert_image() {
    local input_file="$1"
    local filename=$(basename "$input_file")
    local name_without_ext="${filename%.*}"
    local output_file="${OUTPUT_DIR}/${name_without_ext}.pdf"
    
    log_info "正在转换: $filename"
    
    # 检查输出文件是否已存在
    if [ -f "$output_file" ]; then
        log_warning "PDF文件已存在: $(basename "$output_file")"
        read -p "是否覆盖？(y/N): " -n 1 -r
        echo
        if [[ ! $REPLY =~ ^[Yy]$ ]]; then
            log_info "跳过: $filename"
            return 0
        fi
    fi
    
    # 尝试使用ImageMagick转换
    if convert_with_imagemagick "$input_file" "$output_file"; then
        log_success "转换完成: $filename -> $(basename "$output_file")"
        return 0
    fi
    
    # 如果ImageMagick失败，尝试使用Python
    log_info "ImageMagick转换失败，尝试使用Python PIL..."
    if convert_with_python "$input_file" "$output_file"; then
        log_success "转换完成: $filename -> $(basename "$output_file")"
        return 0
    fi
    
    log_error "转换失败: $filename"
    return 1
}

# 主函数
main() {
    log_info "开始图片转PDF转换"
    log_info "图片目录: $IMAGE_DIR"
    log_info "输出目录: $OUTPUT_DIR"
    
    # 检查目录是否存在
    if [ ! -d "$IMAGE_DIR" ]; then
        log_error "图片目录不存在: $IMAGE_DIR"
        exit 1
    fi
    
    # 检查依赖
    if ! check_dependencies; then
        exit 1
    fi
    
    # 创建输出目录
    create_output_dir
    
    # 统计变量
    local total_files=0
    local converted_files=0
    local failed_files=0
    
    # 遍历目录中的图片文件
    log_info "扫描图片文件..."
    
    # 创建文件列表
    local file_list=()
    for format in $SUPPORTED_FORMATS; do
        while IFS= read -r -d $'\0' file; do
            file_list+=("$file")
        done < <(find "$IMAGE_DIR" -maxdepth 1 -type f -iname "*.${format}" -print0)
    done
    
    total_files=${#file_list[@]}
    
    if [ $total_files -eq 0 ]; then
        log_warning "未找到支持的图片文件"
        log_info "支持的格式: $SUPPORTED_FORMATS"
        exit 0
    fi
    
    log_info "找到 $total_files 个图片文件"
    
    # 转换每个文件
    for file in "${file_list[@]}"; do
        if convert_image "$file"; then
            ((converted_files++))
        else
            ((failed_files++))
        fi
        echo
    done
    
    # 输出统计信息
    echo "================================"
    log_info "转换完成！"
    log_info "总计文件: $total_files"
    log_success "成功转换: $converted_files"
    if [ $failed_files -gt 0 ]; then
        log_error "转换失败: $failed_files"
    fi
    log_info "输出目录: $OUTPUT_DIR"
    
    # 显示生成的PDF文件
    if [ $converted_files -gt 0 ]; then
        echo
        log_info "生成的PDF文件:"
        ls -lh "$OUTPUT_DIR"/*.pdf 2>/dev/null || echo "无PDF文件"
    fi
}

# 运行主函数
main "$@"