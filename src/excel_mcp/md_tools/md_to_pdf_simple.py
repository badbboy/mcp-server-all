"""
简化版Markdown转PDF工具
使用与md_exporter-main相同的xhtml2pdf实现方式，但使用简化的CSS样式
"""

import logging
from typing import Any, Dict, Optional
from pathlib import Path

from xhtml2pdf import pisa

from .base_md_tool import BaseMarkdownTool
from .utils.md_utils import MarkdownUtils


class MarkdownToPdfSimpleTool(BaseMarkdownTool):
    """简化版Markdown转PDF工具"""
    
    def __init__(self):
        super().__init__()
        self.supported_extensions = [".md", ".markdown"]
        self.output_extension = ".pdf"
    
    def convert(self, markdown_content: str, output_path: Optional[str] = None, **kwargs) -> Dict[str, Any]:
        """
        转换Markdown内容到PDF（简化版）
        使用与md_exporter-main相同的xhtml2pdf实现方式
        
        Args:
            markdown_content: Markdown内容
            output_path: 输出文件路径
            **kwargs: 其他参数
            
        Returns:
            转换结果字典
        """
        try:
            self.log_operation("convert_to_pdf_simple", output_path=output_path)
            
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
                return self.handle_error(Exception(f"PDF生成失败: {pisa_status.err}"), "convert_to_pdf_simple")
            
            # 获取文件大小
            file_size = Path(final_output_path).stat().st_size
            
            return {
                "success": True,
                "output_path": final_output_path,
                "file_size": file_size,
                "message": f"成功转换Markdown到PDF: {final_output_path}"
            }
            
        except Exception as e:
            return self.handle_error(e, "convert_to_pdf_simple")
    
    @staticmethod
    def _convert_to_html(md_text: str) -> str:
        """
        转换Markdown到HTML（简化版）
        使用与md_exporter-main相同的实现，但使用简化的CSS样式
        """
        # 使用MarkdownUtils转换Markdown到HTML
        html_str = MarkdownUtils.convert_markdown_to_html(md_text)

        # 检查是否包含中文或日文字符
        if not MarkdownUtils.contains_chinese(md_text) and not MarkdownUtils.contains_japanese(md_text):
            # 为英文内容添加简化的CSS样式
            css_style = """
            <style>
                body {
                    font-family: Arial, sans-serif;
                    font-size: 12pt;
                    line-height: 1.5;
                    color: #333;
                    margin: 20px;
                }
                h1 { font-size: 18pt; color: #2c3e50; margin-top: 20px; margin-bottom: 10px; }
                h2 { font-size: 16pt; color: #2c3e50; margin-top: 18px; margin-bottom: 8px; }
                h3 { font-size: 14pt; color: #2c3e50; margin-top: 16px; margin-bottom: 6px; }
                p { margin: 8px 0; }
                code { 
                    background-color: #f5f5f5; 
                    padding: 2px 4px; 
                    font-family: monospace; 
                    font-size: 10pt; 
                }
                pre { 
                    background-color: #f5f5f5; 
                    padding: 10px; 
                    margin: 10px 0; 
                    border: 1px solid #ddd; 
                }
                table { 
                    border-collapse: collapse; 
                    width: 100%; 
                    margin: 10px 0; 
                }
                th, td { 
                    border: 1px solid #ddd; 
                    padding: 6px; 
                    text-align: left; 
                }
            </style>
            """
            return f"{css_style}\n{html_str}"

        # 为中文字符添加特殊CSS样式，与md_exporter-main保持一致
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
            body {{
                font-size: 12pt;
                line-height: 1.5;
                color: #333;
                margin: 20px;
            }}
            h1 {{ font-size: 18pt; margin-top: 20px; margin-bottom: 10px; }}
            h2 {{ font-size: 16pt; margin-top: 18px; margin-bottom: 8px; }}
            h3 {{ font-size: 14pt; margin-top: 16px; margin-bottom: 6px; }}
            p {{ margin: 8px 0; }}
            code {{ 
                background-color: #f5f5f5; 
                padding: 2px 4px; 
                font-family: monospace; 
                font-size: 10pt; 
            }}
            pre {{ 
                background-color: #f5f5f5; 
                padding: 10px; 
                margin: 10px 0; 
                border: 1px solid #ddd; 
            }}
            table {{ 
                border-collapse: collapse; 
                width: 100%; 
                margin: 10px 0; 
            }}
            th, td {{ 
                border: 1px solid #ddd; 
                padding: 6px; 
                text-align: left; 
            }}
        </style>
        """

        result = f"""
        {css_style}
        {html_str}
        """
        return result
