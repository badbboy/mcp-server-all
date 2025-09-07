"""
Markdown转JSON工具
基于md_exporter-main的MarkdownToJsonTool实现
"""

import logging
import json
from typing import Dict, Any, Optional
from enum import StrEnum

from .base_md_tool import BaseMarkdownTool
from .md_to_csv import TableParser

logger = logging.getLogger(__name__)

class JsonOutputStyle(StrEnum):
    """JSON输出样式枚举"""
    JSONL = "jsonl"
    JSON_ARRAY = "json"

class MarkdownToJsonTool(BaseMarkdownTool):
    """Markdown转JSON工具"""
    
    def __init__(self):
        super().__init__()
        self.supported_extensions = ['.json', '.jsonl']
        self.output_extension = '.json'
    
    def convert(self, markdown_content: str, output_path: Optional[str] = None, **kwargs) -> Dict[str, Any]:
        """
        转换Markdown内容到JSON格式
        
        Args:
            markdown_content: Markdown内容
            output_path: 输出文件路径
            **kwargs: 其他参数，包括json_format等
            
        Returns:
            转换结果字典
        """
        try:
            if not self.validate_input(markdown_content):
                return {
                    "success": False,
                    "error": "无效的Markdown内容"
                }
            
            # 获取JSON格式参数
            json_format = kwargs.get('json_format', JsonOutputStyle.JSONL)
            
            # 解析Markdown中的表格
            tables = TableParser.parse_md_to_tables(markdown_content)
            
            if not tables:
                return {
                    "success": False,
                    "error": "Markdown内容中没有找到表格"
                }
            
            results = []
            for i, table in enumerate(tables):
                try:
                    # 转换为JSON格式
                    indent, object_per_line = self._get_json_styles(json_format)
                    json_str = table.to_json(
                        index=False, 
                        orient='records', 
                        force_ascii=False,
                        indent=indent, 
                        lines=object_per_line
                    )
                    
                    # 确定输出文件名
                    if output_path:
                        if len(tables) > 1:
                            # 多个表格时添加序号
                            base_path = output_path.replace('.json', '').replace('.jsonl', '')
                            if json_format == JsonOutputStyle.JSONL:
                                filename = f"{base_path}_{i + 1}.jsonl"
                            else:
                                filename = f"{base_path}_{i + 1}.json"
                        else:
                            filename = output_path
                    else:
                        if json_format == JsonOutputStyle.JSONL:
                            filename = f"output_{i + 1}.jsonl"
                        else:
                            filename = f"output_{i + 1}.json"
                    
                    # 确保输出目录存在
                    if output_path:
                        self.ensure_output_directory(filename)
                    
                    # 保存文件
                    if output_path:
                        with open(filename, 'w', encoding='utf-8') as f:
                            f.write(json_str)
                    
                    results.append({
                        "success": True,
                        "filename": filename,
                        "content": json_str,
                        "table_index": i + 1,
                        "format": json_format
                    })
                    
                except Exception as e:
                    results.append({
                        "success": False,
                        "error": f"转换第{i+1}个表格失败: {str(e)}",
                        "table_index": i + 1
                    })
            
            successful_count = sum(1 for r in results if r["success"])
            
            return {
                "success": successful_count > 0,
                "message": f"成功转换 {successful_count}/{len(tables)} 个表格",
                "results": results,
                "total_tables": len(tables),
                "successful_tables": successful_count
            }
            
        except Exception as e:
            return self.handle_error(e, "JSON转换")
    
    def _get_json_styles(self, output_style: str) -> tuple[int, bool]:
        """
        获取JSON样式配置
        
        Args:
            output_style: 输出样式
            
        Returns:
            (indent, object_per_line) 元组
        """
        match output_style:
            case JsonOutputStyle.JSONL:
                return 0, True
            case JsonOutputStyle.JSON_ARRAY:
                return 2, False
            case _:
                return 0, True
