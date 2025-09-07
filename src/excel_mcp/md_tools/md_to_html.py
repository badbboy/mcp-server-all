"""
Markdown转HTML工具
基于md_exporter-main项目实现
"""

import logging
from typing import Any, Dict, Optional
from pathlib import Path

import markdown

from .base_md_tool import BaseMarkdownTool


class MarkdownToHtmlTool(BaseMarkdownTool):
    """Markdown转HTML工具"""
    
    def __init__(self):
        super().__init__()
        self.supported_extensions = [".md", ".markdown"]
        self.output_extension = ".html"
    
    def convert(self, markdown_content: str, output_path: Optional[str] = None, **kwargs) -> Dict[str, Any]:
        """
        转换Markdown内容到HTML
        
        Args:
            markdown_content: Markdown内容
            output_path: 输出文件路径
            **kwargs: 其他参数
            
        Returns:
            转换结果字典
        """
        try:
            self.log_operation("convert_to_html", output_path=output_path)
            
            # 验证输入
            if not self.validate_input(markdown_content):
                return self.handle_error(ValueError("无效的Markdown内容"), "validate_input")
            
            # 转换Markdown到HTML
            html = markdown.markdown(
                text=markdown_content,
                extensions=["extra", "toc", "codehilite", "tables"]
            )
            
            # 添加HTML文档结构
            full_html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Markdown转换结果</title>
    <style>
        body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif; line-height: 1.6; margin: 2rem; }}
        code {{ background-color: #f6f8fa; padding: 0.2em 0.4em; border-radius: 3px; font-family: 'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace; }}
        pre {{ background-color: #f6f8fa; padding: 1rem; border-radius: 6px; overflow-x: auto; }}
        table {{ border-collapse: collapse; width: 100%; margin: 1rem 0; }}
        th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
        th {{ background-color: #f6f8fa; }}
        blockquote {{ border-left: 4px solid #ddd; margin: 1rem 0; padding-left: 1rem; color: #666; }}
    </style>
</head>
<body>
{html}
</body>
</html>"""
            
            # 获取输出路径（使用基类方法统一处理）
            final_output_path = self.get_output_path(output_path, "output")
            
            # 确保输出目录存在
            self.ensure_output_directory(final_output_path)
            
            # 保存HTML文件
            with open(final_output_path, 'w', encoding='utf-8') as f:
                f.write(full_html)
            
            return {
                "success": True,
                "output_path": final_output_path,
                "file_size": len(full_html.encode('utf-8')),
                "message": f"成功转换Markdown到HTML: {final_output_path}"
            }
            
        except Exception as e:
            return self.handle_error(e, "convert_to_html")
