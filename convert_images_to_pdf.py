#!/usr/bin/env python3
"""
图片转PDF转换脚本
将指定目录下的所有图片文件转换为PDF格式
"""

import os
import sys
from pathlib import Path
import argparse
import time

# 延迟导入PIL，避免导入问题
try:
    from PIL import Image
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False

class ImageToPDFConverter:
    def __init__(self, image_dir, output_dir=None):
        """
        初始化转换器
        
        Args:
            image_dir: 图片目录路径
            output_dir: 输出目录路径（默认为图片目录下的pdf_output）
        """
        self.image_dir = Path(image_dir).expanduser().resolve()
        if output_dir:
            self.output_dir = Path(output_dir).expanduser().resolve()
        else:
            self.output_dir = self.image_dir / "pdf_output"
        
        # 支持的图片格式
        self.supported_formats = {'.jpg', '.jpeg', '.png', '.gif', '.bmp', '.tiff', '.tif', '.webp'}
        
        # 统计信息
        self.stats = {
            'total': 0,
            'converted': 0,
            'failed': 0,
            'skipped': 0
        }
    
    def check_dependencies(self):
        """检查依赖"""
        if not PIL_AVAILABLE:
            print("错误: 缺少Python PIL/Pillow库")
            print("请安装: pip install Pillow")
            return False
        return True
    
    def create_output_dir(self):
        """创建输出目录"""
        try:
            self.output_dir.mkdir(parents=True, exist_ok=True)
            print(f"输出目录: {self.output_dir}")
            return True
        except Exception as e:
            print(f"创建输出目录失败: {e}")
            return False
    
    def get_image_files(self):
        """获取图片文件列表"""
        image_files = []
        
        if not self.image_dir.exists():
            print(f"错误: 图片目录不存在: {self.image_dir}")
            return image_files
        
        for file_path in self.image_dir.iterdir():
            if file_path.is_file():
                ext = file_path.suffix.lower()
                if ext in self.supported_formats:
                    image_files.append(file_path)
        
        return sorted(image_files)
    
    def convert_image_to_pdf(self, image_path, overwrite=False):
        """
        将单个图片转换为PDF
        
        Args:
            image_path: 图片文件路径
            overwrite: 是否覆盖已存在的PDF文件
        
        Returns:
            bool: 转换是否成功
        """
        try:
            # 生成输出文件名
            output_name = image_path.stem + ".pdf"
            output_path = self.output_dir / output_name
            
            # 检查输出文件是否已存在
            if output_path.exists() and not overwrite:
                print(f"  ⚠️  PDF文件已存在: {output_name}")
                return 'skipped'
            
            print(f"  正在转换: {image_path.name} → {output_name}")
            
            # 打开图片
            with Image.open(image_path) as img:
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
                img.save(output_path, 'PDF', resolution=300.0)
                
                # 检查文件大小
                file_size = output_path.stat().st_size
                print(f"    ✓ 转换完成 ({file_size:,} 字节)")
                
                return 'success'
                
        except Exception as e:
            print(f"    ✗ 转换失败: {e}")
            return 'failed'
    
    def run(self, overwrite=False):
        """运行转换"""
        print("=" * 50)
        print("图片转PDF转换器")
        print("=" * 50)
        
        # 检查依赖
        if not self.check_dependencies():
            return False
        
        # 创建输出目录
        if not self.create_output_dir():
            return False
        
        # 获取图片文件
        image_files = self.get_image_files()
        self.stats['total'] = len(image_files)
        
        if self.stats['total'] == 0:
            print(f"\n未找到支持的图片文件")
            print(f"支持的格式: {', '.join(sorted(self.supported_formats))}")
            return True
        
        print(f"\n找到 {self.stats['total']} 个图片文件:")
        for i, img_file in enumerate(image_files, 1):
            print(f"  {i:2d}. {img_file.name}")
        
        print(f"\n开始转换...")
        print("-" * 50)
        
        start_time = time.time()
        
        # 转换每个文件
        for img_file in image_files:
            result = self.convert_image_to_pdf(img_file, overwrite)
            self.stats[result] += 1
        
        # 计算耗时
        elapsed_time = time.time() - start_time
        
        # 输出统计信息
        print("\n" + "=" * 50)
        print("转换完成！")
        print("=" * 50)
        print(f"总计文件: {self.stats['total']}")
        print(f"成功转换: {self.stats['success']}")
        print(f"转换失败: {self.stats['failed']}")
        print(f"跳过文件: {self.stats['skipped']}")
        print(f"耗时: {elapsed_time:.2f} 秒")
        print(f"输出目录: {self.output_dir}")
        
        # 显示生成的PDF文件
        if self.stats['success'] > 0:
            pdf_files = list(self.output_dir.glob("*.pdf"))
            if pdf_files:
                print(f"\n生成的PDF文件 ({len(pdf_files)} 个):")
                for pdf_file in sorted(pdf_files):
                    size = pdf_file.stat().st_size
                    print(f"  • {pdf_file.name} ({size:,} 字节)")
        
        return self.stats['failed'] == 0

def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='将图片转换为PDF')
    parser.add_argument('--image-dir', default='/home/wmh/Documents/证件',
                       help='图片目录路径 (默认: /home/wmh/Documents/证件)')
    parser.add_argument('--output-dir', 
                       help='输出目录路径 (默认: 图片目录下的pdf_output)')
    parser.add_argument('--overwrite', action='store_true',
                       help='覆盖已存在的PDF文件')
    parser.add_argument('--list-formats', action='store_true',
                       help='显示支持的图片格式')
    
    args = parser.parse_args()
    
    # 显示支持的格式
    if args.list_formats:
        formats = {'.jpg', '.jpeg', '.png', '.gif', '.bmp', '.tiff', '.tif', '.webp'}
        print("支持的图片格式:")
        for fmt in sorted(formats):
            print(f"  • {fmt}")
        return
    
    # 运行转换器
    converter = ImageToPDFConverter(args.image_dir, args.output_dir)
    success = converter.run(args.overwrite)
    
    if not success:
        sys.exit(1)

if __name__ == "__main__":
    main()