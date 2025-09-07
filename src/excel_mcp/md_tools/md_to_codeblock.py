"""
Markdown代码块提取工具
基于md_exporter-main的MarkdownToCodeblockTool实现
"""

import logging
import re
import os
from typing import Dict, Any, Optional, List

from .base_md_tool import BaseMarkdownTool

logger = logging.getLogger(__name__)

class MarkdownToCodeblockTool(BaseMarkdownTool):
    """Markdown代码块提取工具"""
    
    def __init__(self):
        super().__init__()
        self.supported_extensions = ['.py', '.js', '.java', '.cpp', '.c', '.html', '.css', '.json', '.xml', '.md']
        self.output_extension = '.txt'
    
    def convert(self, markdown_content: str, output_path: Optional[str] = None, **kwargs) -> Dict[str, Any]:
        """
        提取Markdown内容中的代码块
        
        Args:
            markdown_content: Markdown内容
            output_path: 输出文件路径
            **kwargs: 其他参数，包括language_filter等
            
        Returns:
            转换结果字典
        """
        try:
            if not self.validate_input(markdown_content):
                return {
                    "success": False,
                    "error": "无效的Markdown内容"
                }
            
            # 获取语言过滤器
            language_filter = kwargs.get('language_filter')
            
            # 提取代码块
            code_blocks = self._extract_code_blocks(markdown_content, language_filter)
            
            if not code_blocks:
                return {
                    "success": False,
                    "error": "没有找到代码块"
                }
            
            results = []
            for i, (language, code) in enumerate(code_blocks):
                try:
                    # 确定输出文件名
                    if output_path:
                        if len(code_blocks) > 1:
                            base_path = output_path.replace('.txt', '')
                            if language:
                                filename = f"{base_path}_{i + 1}_{language}.txt"
                            else:
                                filename = f"{base_path}_{i + 1}.txt"
                        else:
                            filename = output_path
                    else:
                        if language:
                            filename = f"codeblock_{i + 1}_{language}.txt"
                        else:
                            filename = f"codeblock_{i + 1}.txt"
                    
                    # 确保输出目录存在
                    if output_path:
                        self.ensure_output_directory(filename)
                    
                    # 保存文件
                    if output_path:
                        with open(filename, 'w', encoding='utf-8') as f:
                            f.write(code)
                    
                    results.append({
                        "success": True,
                        "filename": filename,
                        "content": code,
                        "language": language or "unknown",
                        "code_index": i + 1
                    })
                    
                except Exception as e:
                    results.append({
                        "success": False,
                        "error": f"保存第{i+1}个代码块失败: {str(e)}",
                        "code_index": i + 1
                    })
            
            successful_count = sum(1 for r in results if r["success"])
            
            return {
                "success": successful_count > 0,
                "message": f"成功提取 {successful_count}/{len(code_blocks)} 个代码块",
                "results": results,
                "total_code_blocks": len(code_blocks),
                "successful_code_blocks": successful_count
            }
            
        except Exception as e:
            return self.handle_error(e, "代码块提取")
    
    def _extract_code_blocks(self, markdown_content: str, language_filter: Optional[str] = None) -> List[tuple]:
        """提取代码块"""
        code_blocks = []
        
        # 匹配代码块的正则表达式
        pattern = r'```(\w*)\n(.*?)\n```'
        matches = re.findall(pattern, markdown_content, re.DOTALL)
        
        for language, code in matches:
            # 如果指定了语言过滤器，只提取匹配的代码块
            if language_filter and language.lower() != language_filter.lower():
                continue
            
            code_blocks.append((language, code.strip()))
        
        return code_blocks
