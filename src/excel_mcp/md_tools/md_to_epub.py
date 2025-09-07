"""
Markdown转EPUB工具
基于md_exporter-main的MarkdownToEpubTool实现
"""

import logging
import os
import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory
from typing import Dict, Any, Optional

from .base_md_tool import BaseMarkdownTool

logger = logging.getLogger(__name__)

class MarkdownToEpubTool(BaseMarkdownTool):
    """Markdown转EPUB工具"""
    
    def __init__(self):
        super().__init__()
        self.supported_extensions = ['.epub']
        self.output_extension = '.epub'
    
    def convert(self, markdown_content: str, output_path: Optional[str] = None, **kwargs) -> Dict[str, Any]:
        """
        转换Markdown内容到EPUB格式
        
        Args:
            markdown_content: Markdown内容
            output_path: 输出文件路径
            **kwargs: 其他参数，包括title, author等
            
        Returns:
            转换结果字典
        """
        try:
            if not self.validate_input(markdown_content):
                return {
                    "success": False,
                    "error": "无效的Markdown内容"
                }
            
            # 获取元数据参数
            title = kwargs.get('title', 'Markdown Document')
            author = kwargs.get('author', 'md_exporter')
            
            # 确定输出文件名
            filename = output_path or "output.epub"
            if not filename.endswith('.epub'):
                filename += '.epub'
            
            # 确保输出目录存在
            if output_path:
                self.ensure_output_directory(filename)
            
            # 使用mark2epub转换
            result = self._convert_with_mark2epub(markdown_content, filename, title, author)
            
            if result["success"]:
                return {
                    "success": True,
                    "message": "成功转换Markdown为EPUB格式",
                    "filename": filename,
                    "title": title,
                    "author": author
                }
            else:
                return result
            
        except Exception as e:
            return self.handle_error(e, "EPUB转换")
    
    def _convert_with_mark2epub(self, md_text: str, output_filename: str, title: str, author: str) -> Dict[str, Any]:
        """使用mark2epub工具转换"""
        try:
            # 获取当前脚本目录
            current_script_folder = os.path.dirname(os.path.abspath(__file__))
            mark2epub_path = os.path.join(current_script_folder, "mark2epub", "mark2epub.py")
            skeleton_path = os.path.join(current_script_folder, "mark2epub", "skeleton")
            
            # 检查mark2epub工具是否存在
            if not os.path.exists(mark2epub_path):
                return {
                    "success": False,
                    "error": f"mark2epub工具未找到: {mark2epub_path}"
                }
            
            # 创建临时目录
            with TemporaryDirectory(ignore_cleanup_errors=True) as temp_dir:
                # 复制骨架资源
                if os.path.exists(skeleton_path):
                    shutil.copytree(skeleton_path, temp_dir, dirs_exist_ok=True)
                
                # 写入Markdown文件
                md_file_path = os.path.join(temp_dir, "markdown.md")
                Path(md_file_path).write_text(md_text, encoding="utf-8")
                
                # 创建description.json
                description_json = f"""{{
    "metadata": {{
        "dc:title": "{title}",
        "dc:creator": "{author}",
        "dc:language": "zh-CN",
        "dc:identifier": "markdown-document",
        "dc:source": "",
        "meta": "",
        "dc:date": "2025-01-01",
        "dc:publisher": "",
        "dc:contributor": "",
        "dc:rights": "",
        "dc:description": "",
        "dc:subject": ""
    }},
    "default_css": ["code_styles.css", "general.css"],
    "chapters": [
        {{"markdown": "markdown.md", "css": ""}}
    ]
}}"""
                
                description_json_path = os.path.join(temp_dir, "description.json")
                Path(description_json_path).write_text(description_json, encoding="utf-8")
                
                # 执行转换命令
                python_exec = sys.executable or "python3"
                cmd = [python_exec, mark2epub_path, temp_dir, output_filename]
                
                result = subprocess.run(
                    cmd,
                    timeout=60,  # 60秒超时
                    capture_output=True,
                    text=True
                )
                
                if result.returncode != 0:
                    return {
                        "success": False,
                        "error": f"mark2epub转换失败: {result.stderr}"
                    }
                
                return {
                    "success": True,
                    "message": "EPUB转换成功"
                }
                
        except subprocess.TimeoutExpired:
            return {
                "success": False,
                "error": "EPUB转换超时"
            }
        except Exception as e:
            return {
                "success": False,
                "error": f"EPUB转换失败: {str(e)}"
            }
