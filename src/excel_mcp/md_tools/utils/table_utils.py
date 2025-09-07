"""
表格工具类
基于md_exporter-main的TableParser实现
"""

import re
import pandas as pd
from typing import List, Optional

class TableParser:
    """表格解析器"""
    
    SUGGESTED_SHEET_NAME = "suggested_sheet_name"
    
    @staticmethod
    def parse_md_to_tables(markdown_content: str) -> List[pd.DataFrame]:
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
    def _parse_table_lines(table_lines: List[str]) -> Optional[pd.DataFrame]:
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
