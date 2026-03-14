#!/usr/bin/env python3
"""
简单的图片转PDF转换脚本
避免导入冲突问题
"""

import os
import sys
import subprocess
import glob

def check_dependencies():
    """检查依赖"""
    try:
        # 尝试导入PIL
        import importlib
        importlib.import_module('PIL.Image')
        return True
    except ImportError:
        print("错误: 缺少Python PIL/Pillow库")
        print("请安装: pip install Pillow")
        return False

def convert_images_to_pdf(image_dir, output_dir=None, overwrite=False):
    """
    转换图片为PDF
    
    Args:
        image_dir: 图片目录
        output_dir: 输出目录
        overwrite: 是否覆盖已存在的文件
    """
    # 确保使用绝对路径
    image_dir = os.path.abspath(os.path.expanduser(image_dir))
    
    if output_dir:
        output_dir = os.path.abspath(os.path.expanduser(output_dir))
    else:
        output_dir = os.path.join(image_dir, "pdf_output")
    
    # 创建输出目录
    os.makedirs(output_dir, exist_ok=True)
    
    print(f"图片目录: {image_dir}")
    print(f"输出目录: {output_dir}")
    print()
    
    # 支持的图片格式
    extensions = ['*.jpg', '*.jpeg', '*.png', '*.gif', '*.bmp', '*.tiff', '*.tif', '*.webp']
    
    # 收集所有图片文件
    image_files = []
    for ext in extensions:
        pattern = os.path.join(image_dir, ext)
        image_files.extend(glob.glob(pattern))
        pattern = os.path.join(image_dir, ext.upper())
        image_files.extend(glob.glob(pattern))
    
    if not image_files:
        print("未找到图片文件")
        return
    
    print(f"找到 {len(image_files)} 个图片文件:")
    for img in sorted(image_files):
        print(f"  • {os.path.basename(img)}")
    
    print("\n开始转换...")
    print("-" * 50)
    
    success_count = 0
    fail_count = 0
    skip_count = 0
    
    # 导入PIL（在函数内部导入，避免全局导入冲突）
    try:
        from PIL import Image
    except ImportError as e:
        print(f"导入PIL失败: {e}")
        print("请确保没有名为 'datetime.py' 的文件在当前目录")
        return
    
    for img_path in sorted(image_files):
        img_name = os.path.basename(img_path)
        pdf_name = os.path.splitext(img_name)[0] + ".pdf"
        pdf_path = os.path.join(output_dir, pdf_name)
        
        print(f"转换: {img_name} → {pdf_name}")
        
        # 检查是否已存在
        if os.path.exists(pdf_path) and not overwrite:
            print(f"  ⚠️  已存在，跳过")
            skip_count += 1
            continue
        
        try:
            # 打开图片
            with Image.open(img_path) as img:
                # 转换为RGB模式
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
                img.save(pdf_path, 'PDF', resolution=300.0)
                
                # 获取文件大小
                size = os.path.getsize(pdf_path)
                print(f"  ✓ 成功 ({size:,} 字节)")
                success_count += 1
                
        except Exception as e:
            print(f"  ✗ 失败: {e}")
            fail_count += 1
    
    # 输出结果
    print("\n" + "=" * 50)
    print("转换完成！")
    print("=" * 50)
    print(f"总计文件: {len(image_files)}")
    print(f"成功转换: {success_count}")
    print(f"转换失败: {fail_count}")
    print(f"跳过文件: {skip_count}")
    print(f"输出目录: {output_dir}")
    
    if success_count > 0:
        print(f"\n生成的PDF文件:")
        pdf_files = glob.glob(os.path.join(output_dir, "*.pdf"))
        for pdf in sorted(pdf_files):
            size = os.path.getsize(pdf)
            name = os.path.basename(pdf)
            print(f"  • {name} ({size:,} 字节)")

def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description='将图片转换为PDF')
    parser.add_argument('--image-dir', default='/home/wmh/Documents/证件',
                       help='图片目录路径 (默认: /home/wmh/Documents/证件)')
    parser.add_argument('--output-dir', 
                       help='输出目录路径 (默认: 图片目录下的pdf_output)')
    parser.add_argument('--overwrite', action='store_true',
                       help='覆盖已存在的PDF文件')
    
    args = parser.parse_args()
    
    # 检查依赖
    if not check_dependencies():
        sys.exit(1)
    
    # 运行转换
    convert_images_to_pdf(args.image_dir, args.output_dir, args.overwrite)

if __name__ == "__main__":
    main()