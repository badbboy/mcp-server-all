"""
Markdown转PNG工具
基于md_exporter-main的MarkdownToPngTool实现
"""

import logging
import io
import zipfile
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import Dict, Any, Optional

import pymupdf
from PIL import Image
from xhtml2pdf import pisa

from .base_md_tool import BaseMarkdownTool
from .utils.md_utils import MarkdownUtils

logger = logging.getLogger(__name__)

class MarkdownToPngTool(BaseMarkdownTool):
    """Markdown转PNG工具"""
    
    def __init__(self):
        super().__init__()
        self.supported_extensions = ['.png', '.zip']
        self.output_extension = '.png'
    
    def convert(self, markdown_content: str, output_path: Optional[str] = None, **kwargs) -> Dict[str, Any]:
        """
        转换Markdown内容到PNG格式
        
        Args:
            markdown_content: Markdown内容
            output_path: 输出文件路径
            **kwargs: 其他参数，包括width, height, background_color, is_compress等
            
        Returns:
            转换结果字典
        """
        try:
            if not self.validate_input(markdown_content):
                return {
                    "success": False,
                    "error": "无效的Markdown内容"
                }
            
            # 获取参数
            width = kwargs.get('width', 800)
            height = kwargs.get('height', 600)
            background_color = kwargs.get('background_color', 'white')
            is_compress = kwargs.get('is_compress', True)
            
            # 转换Markdown为HTML
            html_str = self._convert_to_html(markdown_content)
            
            # 生成PDF
            pdf_bytes = pisa.CreatePDF(
                src=html_str,
                dest_bytes=True,
                encoding="utf-8",
                capacity=500 * 1024 * 1024,  # 500 MB capacity limit
            )
            
            # 使用PyMuPDF将PDF转换为PNG
            doc = pymupdf.open(stream=pdf_bytes)
            total_page_count = doc.page_count
            
            images_for_zip = []
            zoom = 2
            
            for page_num in range(total_page_count):
                page = doc.load_page(page_num)
                mat = pymupdf.Matrix(zoom, zoom)
                pix = page.get_pixmap(matrix=mat)
                
                # 转换为PIL Image
                img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
                
                # 调整图片大小
                if width and height:
                    img = img.resize((width, height), Image.Resampling.LANCZOS)
                
                # 设置背景颜色
                if background_color and background_color != 'white':
                    background = Image.new('RGB', img.size, background_color)
                    if img.mode == 'RGBA':
                        background.paste(img, mask=img.split()[-1])
                    else:
                        background.paste(img)
                    img = background
                
                # 保存为PNG
                img_buffer = io.BytesIO()
                img.save(img_buffer, format="PNG")
                img_buffer.seek(0)
                image_bytes = img_buffer.getvalue()
                
                # 创建文件名
                if total_page_count > 1:
                    image_filename = f"output_page{page_num + 1}.png"
                else:
                    image_filename = "output.png"
                
                if not is_compress:
                    # 直接保存单个图片
                    if output_path:
                        if total_page_count > 1:
                            base_path = output_path.replace('.png', '')
                            filename = f"{base_path}_page{page_num + 1}.png"
                        else:
                            filename = output_path
                        
                        self.ensure_output_directory(filename)
                        with open(filename, 'wb') as f:
                            f.write(image_bytes)
                    
                    images_for_zip.append({
                        "filename": image_filename,
                        "content": image_bytes,
                        "page": page_num + 1
                    })
                else:
                    # 收集图片用于压缩
                    images_for_zip.append({
                        "filename": image_filename,
                        "content": image_bytes,
                        "page": page_num + 1
                    })
            
            if is_compress and len(images_for_zip) > 1:
                # 创建ZIP文件
                zip_filename = output_path or "output.zip"
                if not zip_filename.endswith('.zip'):
                    zip_filename += '.zip'
                
                self.ensure_output_directory(zip_filename)
                
                with zipfile.ZipFile(zip_filename, mode='w', compression=zipfile.ZIP_DEFLATED) as zip_file:
                    for img_data in images_for_zip:
                        zip_file.writestr(img_data["filename"], img_data["content"])
                
                return {
                    "success": True,
                    "message": f"成功转换 {total_page_count} 页为PNG图片并打包为ZIP",
                    "filename": zip_filename,
                    "total_pages": total_page_count,
                    "format": "zip"
                }
            else:
                # 返回单个或多个PNG文件
                return {
                    "success": True,
                    "message": f"成功转换 {total_page_count} 页为PNG图片",
                    "images": images_for_zip,
                    "total_pages": total_page_count,
                    "format": "png"
                }
            
        except Exception as e:
            return self.handle_error(e, "PNG转换")
    
    def _convert_to_html(self, md_text: str) -> str:
        """转换Markdown为HTML"""
        # 使用MarkdownUtils转换
        html_str = MarkdownUtils.convert_markdown_to_html(md_text)
        
        # 如果包含中文或日文，添加字体支持
        if not MarkdownUtils.contains_chinese(md_text) and not MarkdownUtils.contains_japanese(md_text):
            return html_str
        
        # 添加中文字体支持
        font_families = ",".join([
            "Sans-serif",  # for English
            "STSong-Light",  # for Simplified Chinese
            "MSung-Light",  # for Traditional Chinese
            "HeiseiMin-W3",  # for Japanese
        ])
        
        css_style = f"""
        <style>
            html {{
                -pdf-word-wrap: CJK;
                font-family: "{font_families}"; 
            }}
        </style>
        """
        
        return f"{css_style}\n{html_str}"
