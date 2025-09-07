"""
Markdown转PDF工具
基于md_exporter-main项目实现，使用相同的xhtml2pdf工具
"""

import logging
from typing import Any, Dict, Optional
from pathlib import Path

from xhtml2pdf import pisa

from .base_md_tool import BaseMarkdownTool
from .utils.md_utils import MarkdownUtils


class MarkdownToPdfTool(BaseMarkdownTool):
    """Markdown转PDF工具"""
    
    def __init__(self):
        super().__init__()
        self.supported_extensions = [".md", ".markdown"]
        self.output_extension = ".pdf"
    
    def convert(self, markdown_content: str, output_path: Optional[str] = None, **kwargs) -> Dict[str, Any]:
        """
        转换Markdown内容到PDF
        使用与md_exporter-main完全相同的实现方式
        
        Args:
            markdown_content: Markdown内容
            output_path: 输出文件路径
            **kwargs: 其他参数
            
        Returns:
            转换结果字典
        """
        try:
            self.log_operation("convert_to_pdf", output_path=output_path)
            
            # 验证输入
            if not self.validate_input(markdown_content):
                return self.handle_error(ValueError("无效的Markdown内容"), "validate_input")
            
            # 使用与md_exporter-main相同的方式转换HTML
            html_str = self._convert_to_html(markdown_content)
            
            # 获取输出路径（使用基类方法统一处理）
            final_output_path = self.get_output_path(output_path, "output")
            
            # 确保输出目录存在
            self.ensure_output_directory(final_output_path)
            
            # 使用与md_exporter-main完全相同的xhtml2pdf参数
            with open(final_output_path, 'wb') as output_file:
                pisa_status = pisa.CreatePDF(
                    src=html_str,
                    dest=output_file,
                    encoding="utf-8",
                    capacity=400 * 1024 * 1024,  # 400 MB capacity limit，与md_exporter-main保持一致
                )
            
            if pisa_status.err:
                return self.handle_error(Exception(f"PDF生成失败: {pisa_status.err}"), "convert_to_pdf")
            
            # 获取文件大小
            file_size = Path(final_output_path).stat().st_size
            
            return {
                "success": True,
                "output_path": final_output_path,
                "file_size": file_size,
                "message": f"成功转换Markdown到PDF: {final_output_path}"
            }
            
        except Exception as e:
            return self.handle_error(e, "convert_to_pdf")
    
    @staticmethod
    def _convert_to_html(md_text: str) -> str:
        """
        转换Markdown到HTML
        使用与md_exporter-main完全相同的实现
        """
        # 使用MarkdownUtils转换Markdown到HTML
        html_str = MarkdownUtils.convert_markdown_to_html(md_text)

        # 检查是否包含中文或日文字符
        if not MarkdownUtils.contains_chinese(md_text) and not MarkdownUtils.contains_japanese(md_text):
            return html_str

        # 为中文字符添加特殊CSS样式，与md_exporter-main保持一致
        # 已知的PDF默认支持的亚洲字体 (Acrobat Reader)
        # https://xhtml2pdf.readthedocs.io/en/latest/reference.html#asian-fonts-support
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
                font-family:  "{font_families}"; 
            }}
        </style>
        """

        result = f"""
        {css_style}
        {html_str}
        """
        return result
