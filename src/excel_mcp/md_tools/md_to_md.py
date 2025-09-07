"""
Markdown转Markdown工具
基于md_exporter-main的MarkdownToMarkdownTool实现
用于Markdown格式化和清理
"""

import logging
from typing import Dict, Any, Optional
import re

from .base_md_tool import BaseMarkdownTool

logger = logging.getLogger(__name__)

class MarkdownToMarkdownTool(BaseMarkdownTool):
    """Markdown转Markdown工具"""
    
    def __init__(self):
        super().__init__()
        self.supported_extensions = ['.md', '.markdown']
        self.output_extension = '.md'
    
    def convert(self, markdown_content: str, output_path: Optional[str] = None, **kwargs) -> Dict[str, Any]:
        """
        格式化和清理Markdown内容
        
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
            
            # 清理和格式化Markdown
            cleaned_markdown = self._clean_markdown(markdown_content)
            
            # 获取输出路径（使用基类方法统一处理）
            final_output_path = self.get_output_path(output_path, "cleaned_output")
            
            # 确保输出目录存在
            self.ensure_output_directory(final_output_path)
            
            # 保存文件
            with open(final_output_path, 'w', encoding='utf-8') as f:
                f.write(cleaned_markdown)
            
            return {
                "success": True,
                "message": "成功清理和格式化Markdown内容",
                "filename": final_output_path,
                "content": cleaned_markdown,
                "original_length": len(markdown_content),
                "cleaned_length": len(cleaned_markdown)
            }
            
        except Exception as e:
            return self.handle_error(e, "Markdown清理")
    
    def _clean_markdown(self, markdown_content: str) -> str:
        """清理和格式化Markdown内容"""
        # 移除多余的空行
        lines = markdown_content.split('\n')
        cleaned_lines = []
        prev_empty = False
        
        for line in lines:
            is_empty = line.strip() == ''
            if not (is_empty and prev_empty):
                cleaned_lines.append(line)
            prev_empty = is_empty
        
        # 确保标题前后有空行
        result_lines = []
        for i, line in enumerate(cleaned_lines):
            if line.strip().startswith('#'):
                # 标题前添加空行（除非是第一个元素）
                if i > 0 and result_lines and result_lines[-1].strip() != '':
                    result_lines.append('')
                result_lines.append(line)
                # 标题后添加空行（除非下一行也是标题或空行）
                if i < len(cleaned_lines) - 1:
                    next_line = cleaned_lines[i + 1]
                    if not next_line.strip().startswith('#') and next_line.strip() != '':
                        result_lines.append('')
            else:
                result_lines.append(line)
        
        return '\n'.join(result_lines)
