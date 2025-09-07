"""
Markdown转HTML文本工具
基于md_exporter-main的MarkdownToHtmlTextTool实现
"""

import logging
from typing import Dict, Any, Optional
from bs4 import BeautifulSoup

from .base_md_tool import BaseMarkdownTool
from .utils.md_utils import MarkdownUtils

logger = logging.getLogger(__name__)

class MarkdownToHtmlTextTool(BaseMarkdownTool):
    """Markdown转HTML文本工具"""
    
    def __init__(self):
        super().__init__()
        self.supported_extensions = ['.html', '.txt']
        self.output_extension = '.html'
    
    def convert(self, markdown_content: str, output_path: Optional[str] = None, **kwargs) -> Dict[str, Any]:
        """
        转换Markdown内容到HTML文本格式
        
        Args:
            markdown_content: Markdown内容
            output_path: 输出文件路径
            **kwargs: 其他参数
            
        Returns:
            转换结果字典
        """
        try:
            if not self.validate_input(markdown_content):
                return {
                    "success": False,
                    "error": "无效的Markdown内容"
                }
            
            # 转换Markdown为HTML
            html_str = MarkdownUtils.convert_markdown_to_html(markdown_content)
            
            # 提取纯文本内容
            soup = BeautifulSoup(html_str, 'html.parser')
            text_content = soup.get_text()
            
            # 清理文本
            cleaned_text = self._clean_text(text_content)
            
            # 确定输出文件名
            filename = output_path or "output.html"
            if not filename.endswith('.html'):
                filename += '.html'
            
            # 确保输出目录存在
            if output_path:
                self.ensure_output_directory(filename)
            
            # 保存文件
            if output_path:
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write(cleaned_text)
            
            return {
                "success": True,
                "message": "成功转换Markdown为HTML文本格式",
                "filename": filename,
                "content": cleaned_text,
                "original_html": html_str
            }
            
        except Exception as e:
            return self.handle_error(e, "HTML文本转换")
    
    def _clean_text(self, text: str) -> str:
        """清理文本内容"""
        # 移除多余的空行和空格
        lines = text.split('\n')
        cleaned_lines = []
        
        for line in lines:
            cleaned_line = line.strip()
            if cleaned_line:
                cleaned_lines.append(cleaned_line)
            elif cleaned_lines and cleaned_lines[-1] != '':
                cleaned_lines.append('')
        
        return '\n'.join(cleaned_lines)
