"""
Markdown转CSV工具
基于md_exporter-main的MarkdownToCsvTool实现
"""

import logging
from typing import Dict, Any, Optional
import pandas as pd
import re

from .base_md_tool import BaseMarkdownTool
from .utils.table_utils import TableParser

logger = logging.getLogger(__name__)

class MarkdownToCsvTool(BaseMarkdownTool):
    """Markdown转CSV工具"""
    
    def __init__(self):
        super().__init__()
        self.supported_extensions = ['.csv']
        self.output_extension = '.csv'
    
    def convert(self, markdown_content: str, output_path: Optional[str] = None, **kwargs) -> Dict[str, Any]:
        """
        转换Markdown内容到CSV格式
        
        Args:
            markdown_content: Markdown内容
            output_path: 输出文件路径
            **kwargs: 其他参数，包括delimiter等
            
        Returns:
            转换结果字典
        """
        try:
            if not self.validate_input(markdown_content):
                return {
                    "success": False,
                    "error": "无效的Markdown内容"
                }
            
            # 解析Markdown中的表格
            tables = TableParser.parse_md_to_tables(markdown_content)
            
            if not tables:
                return {
                    "success": False,
                    "error": "Markdown内容中没有找到表格"
                }
            
            # 获取分隔符参数
            delimiter = kwargs.get('delimiter', ',')
            
            results = []
            for i, table in enumerate(tables):
                try:
                    # 转换为CSV格式
                    csv_str = table.to_csv(index=False, encoding="utf-8", sep=delimiter)
                    
                    # 确定输出文件名
                    if output_path:
                        if len(tables) > 1:
                            # 多个表格时添加序号
                            base_path = output_path.replace('.csv', '')
                            filename = f"{base_path}_{i + 1}.csv"
                        else:
                            filename = output_path
                    else:
                        filename = f"output_{i + 1}.csv"
                    
                    # 确保输出目录存在
                    if output_path:
                        self.ensure_output_directory(filename)
                    
                    # 保存文件
                    if output_path:
                        with open(filename, 'w', encoding='utf-8') as f:
                            f.write(csv_str)
                    
                    results.append({
                        "success": True,
                        "filename": filename,
                        "content": csv_str,
                        "table_index": i + 1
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
            return self.handle_error(e, "CSV转换")


class TableParser:
    """表格解析器，从md_exporter-main移植"""
    
    @staticmethod
    def parse_md_to_tables(markdown_content: str):
        """解析Markdown内容中的表格"""
        tables = []
        
        # 使用正则表达式匹配表格
        table_pattern = r'\|.*\|'
        lines = markdown_content.split('\n')
        
        current_table_lines = []
        in_table = False
        
        for line in lines:
            line = line.strip()
            if re.match(table_pattern, line):
                if not in_table:
                    in_table = True
                current_table_lines.append(line)
            else:
                if in_table and current_table_lines:
                    # 处理当前表格
                    table_df = TableParser._parse_table_lines(current_table_lines)
                    if table_df is not None:
                        tables.append(table_df)
                    current_table_lines = []
                    in_table = False
        
        # 处理最后一个表格
        if in_table and current_table_lines:
            table_df = TableParser._parse_table_lines(current_table_lines)
            if table_df is not None:
                tables.append(table_df)
        
        return tables
    
    @staticmethod
    def _parse_table_lines(table_lines):
        """解析表格行"""
        if len(table_lines) < 2:
            return None
        
        # 解析表头
        header_line = table_lines[0]
        headers = [cell.strip() for cell in header_line.split('|')[1:-1]]
        
        # 跳过分隔行（第二行）
        data_lines = table_lines[2:]
        
        # 解析数据行
        data = []
        for line in data_lines:
            cells = [cell.strip() for cell in line.split('|')[1:-1]]
            if len(cells) == len(headers):
                data.append(cells)
        
        if not data:
            return None
        
        # 创建DataFrame
        df = pd.DataFrame(data, columns=headers)
        return df
