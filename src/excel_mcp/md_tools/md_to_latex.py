"""
Markdown转LaTeX工具
基于md_exporter-main的MarkdownToLatexTool实现
"""

import logging
from typing import Dict, Any, Optional
import mistune

from .base_md_tool import BaseMarkdownTool

logger = logging.getLogger(__name__)

class MarkdownToLatexTool(BaseMarkdownTool):
    """Markdown转LaTeX工具"""
    
    def __init__(self):
        super().__init__()
        self.supported_extensions = ['.tex', '.latex']
        self.output_extension = '.tex'
    
    def convert(self, markdown_content: str, output_path: Optional[str] = None, **kwargs) -> Dict[str, Any]:
        """
        转换Markdown内容到LaTeX格式
        
        Args:
            markdown_content: Markdown内容
            output_path: 输出文件路径
            **kwargs: 其他参数，包括document_class等
            
        Returns:
            转换结果字典
        """
        try:
            if not self.validate_input(markdown_content):
                return {
                    "success": False,
                    "error": "无效的Markdown内容"
                }
            
            # 获取文档类参数
            document_class = kwargs.get('document_class', 'article')
            
            # 使用mistune转换Markdown为LaTeX
            renderer = mistune.create_markdown(
                renderer=mistune.LaTeXRenderer(),
                plugins=['strikethrough', 'footnotes', 'table']
            )
            
            latex_content = renderer(markdown_content)
            
            # 添加LaTeX文档结构
            full_latex = self._wrap_latex_document(latex_content, document_class)
            
            # 获取输出路径（使用基类方法统一处理）
            final_output_path = self.get_output_path(output_path, "output")
            
            # 确保输出目录存在
            self.ensure_output_directory(final_output_path)
            
            # 保存文件
            with open(final_output_path, 'w', encoding='utf-8') as f:
                f.write(full_latex)
            
            return {
                "success": True,
                "message": "成功转换Markdown为LaTeX格式",
                "filename": final_output_path,
                "content": full_latex,
                "document_class": document_class
            }
            
        except Exception as e:
            return self.handle_error(e, "LaTeX转换")
    
    def _wrap_latex_document(self, content: str, document_class: str) -> str:
        """包装LaTeX文档结构"""
        return f"""\\documentclass{{{document_class}}}
\\usepackage[utf8]{{inputenc}}
\\usepackage{{amsmath}}
\\usepackage{{amsfonts}}
\\usepackage{{amssymb}}
\\usepackage{{graphicx}}
\\usepackage{{booktabs}}
\\usepackage{{longtable}}
\\usepackage{{array}}
\\usepackage{{multirow}}
\\usepackage{{wrapfig}}
\\usepackage{{float}}
\\usepackage{{colortbl}}
\\usepackage{{pdflscape}}
\\usepackage{{tabu}}
\\usepackage{{threeparttable}}
\\usepackage{{threeparttablex}}
\\usepackage{{makecell}}
\\usepackage{{xcolor}}

\\begin{{document}}

{content}

\\end{{document}}"""
