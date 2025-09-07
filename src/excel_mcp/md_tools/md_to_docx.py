"""
Markdown转DOCX工具
基于md_exporter-main项目实现
"""

import io
import logging
import re
import os
from typing import Any, Dict, Optional
from pathlib import Path

import markdown
from docx import Document
from docx.oxml.ns import qn
from htmldocx import HtmlToDocx

from .base_md_tool import BaseMarkdownTool


class DocxFontEnum:
    """DOCX字体枚举"""
    TIMES_NEW_ROMAN = "Times New Roman"
    SONG_TI = "宋体"


class MarkdownToDocxTool(BaseMarkdownTool):
    """Markdown转DOCX工具"""
    
    def __init__(self):
        super().__init__()
        self.supported_extensions = [".md", ".markdown"]
        self.output_extension = ".docx"
    
    def convert(self, markdown_content: str, output_path: Optional[str] = None, **kwargs) -> Dict[str, Any]:
        """
        转换Markdown内容到DOCX
        
        Args:
            markdown_content: Markdown内容
            output_path: 输出文件路径
            **kwargs: 其他参数
            
        Returns:
            转换结果字典
        """
        try:
            self.log_operation("convert_to_docx", output_path=output_path)
            
            # 验证输入
            if not self.validate_input(markdown_content):
                return self.handle_error(ValueError("无效的Markdown内容"), "validate_input")
            
            # 转换Markdown到HTML
            html = markdown.markdown(
                text=markdown_content, 
                extensions=["extra", "toc"]
            )
            
            # 使用HtmlToDocx转换HTML到DOCX
            new_parser = HtmlToDocx()
            doc: Document = new_parser.parse_html_string(html)
            
            # 设置字体
            try:
                self.set_fonts_for_all_runs(doc)
            except Exception as e:
                self.logger.warning(f"设置字体失败: {e}")
            
            # 获取输出路径（使用基类方法统一处理）
            final_output_path = self.get_output_path(output_path, "output")
            
            # 确保输出目录存在
            self.ensure_output_directory(final_output_path)
            
            # 保存文档
            doc.save(final_output_path)
            
            # 读取文件内容
            with open(final_output_path, 'rb') as f:
                file_bytes = f.read()
            
            return {
                "success": True,
                "output_path": final_output_path,
                "file_size": len(file_bytes),
                "message": f"成功转换Markdown到DOCX: {final_output_path}"
            }
            
        except Exception as e:
            return self.handle_error(e, "convert_to_docx")
    
    def is_contains_chinese_chars(self, text: str) -> bool:
        """检查是否包含中文字符"""
        return bool(re.search(r'[\u4e00-\u9fff]', text))
    
    def set_chinese_fonts(self, doc: Document):
        """设置中文字体"""
        style = doc.styles['Normal']
        font = style.font
        font.name = DocxFontEnum.TIMES_NEW_ROMAN
        rPr = style.element.get_or_add_rPr()
        rPr.rFonts.set(qn('w:eastAsia'), DocxFontEnum.SONG_TI)
    
    def set_fonts_for_all_runs(self, doc: Document):
        """为所有文本元素设置字体"""
        try:
            # 设置全局字体
            self.set_chinese_fonts(doc)
            
            # 为所有段落设置字体
            for paragraph in doc.paragraphs:
                for run in paragraph.runs:
                    if self.is_contains_chinese_chars(run.text):
                        run.font.name = DocxFontEnum.SONG_TI
                    else:
                        run.font.name = DocxFontEnum.TIMES_NEW_ROMAN
            
            # 为表格中的文本设置字体
            for table in doc.tables:
                for row in table.rows:
                    for cell in row.cells:
                        for paragraph in cell.paragraphs:
                            for run in paragraph.runs:
                                if self.is_contains_chinese_chars(run.text):
                                    run.font.name = DocxFontEnum.SONG_TI
                                else:
                                    run.font.name = DocxFontEnum.TIMES_NEW_ROMAN
        except Exception as e:
            self.logger.warning(f"设置字体时出错: {e}")
