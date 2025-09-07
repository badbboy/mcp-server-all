"""
Markdown转RST工具
基于md_exporter-main的MarkdownToRstTool实现
"""

import logging
from typing import Dict, Any, Optional
import mistune

from .base_md_tool import BaseMarkdownTool

logger = logging.getLogger(__name__)

class MarkdownToRstTool(BaseMarkdownTool):
    """Markdown转RST工具"""
    
    def __init__(self):
        super().__init__()
        self.supported_extensions = ['.rst']
        self.output_extension = '.rst'
    
    def convert(self, markdown_content: str, output_path: Optional[str] = None, **kwargs) -> Dict[str, Any]:
        """
        转换Markdown内容到RST格式
        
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
            
            # 使用mistune转换Markdown为RST
            renderer = mistune.create_markdown(
                renderer=mistune.RstRenderer(),
                plugins=['strikethrough', 'footnotes', 'table']
            )
            
            rst_content = renderer(markdown_content)
            
            # 确定输出文件名
            filename = output_path or "output.rst"
            if not filename.endswith('.rst'):
                filename += '.rst'
            
            # 确保输出目录存在
            if output_path:
                self.ensure_output_directory(filename)
            
            # 保存文件
            if output_path:
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write(rst_content)
            
            return {
                "success": True,
                "message": "成功转换Markdown为RST格式",
                "filename": filename,
                "content": rst_content
            }
            
        except Exception as e:
            return self.handle_error(e, "RST转换")
