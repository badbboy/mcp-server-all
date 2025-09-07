"""
Markdown转XLSX工具
基于md_exporter-main项目实现
"""

import logging
import re
from typing import Any, Dict, Optional, List
from pathlib import Path

import pandas as pd
import markdown
from bs4 import BeautifulSoup

from .base_md_tool import BaseMarkdownTool


class MarkdownToXlsxTool(BaseMarkdownTool):
    """Markdown转XLSX工具"""
    
    def __init__(self):
        super().__init__()
        self.supported_extensions = [".md", ".markdown"]
        self.output_extension = ".xlsx"
    
    def convert(self, markdown_content: str, output_path: Optional[str] = None, **kwargs) -> Dict[str, Any]:
        """
        转换Markdown内容到XLSX
        
        Args:
            markdown_content: Markdown内容
            output_path: 输出文件路径
            **kwargs: 其他参数
            
        Returns:
            转换结果字典
        """
        try:
            self.log_operation("convert_to_xlsx", output_path=output_path)
            
            # 验证输入
            if not self.validate_input(markdown_content):
                return self.handle_error(ValueError("无效的Markdown内容"), "validate_input")
            
            # 转换Markdown到HTML
            html = markdown.markdown(
                text=markdown_content,
                extensions=["extra", "toc", "codehilite", "tables"]
            )
            
            # 解析HTML
            soup = BeautifulSoup(html, 'html.parser')
            
            # 提取表格数据
            tables_data = self.extract_tables(soup)
            
            # 提取其他内容
            other_content = self.extract_other_content(soup)
            
            # 获取输出路径（使用基类方法统一处理）
            final_output_path = self.get_output_path(output_path, "output")
            
            # 确保输出目录存在
            self.ensure_output_directory(final_output_path)
            
            # 创建Excel文件
            with pd.ExcelWriter(final_output_path, engine='openpyxl') as writer:
                # 写入表格数据
                for i, table_data in enumerate(tables_data):
                    if table_data['data']:
                        df = pd.DataFrame(table_data['data'])
                        sheet_name = f"Table_{i+1}"
                        df.to_excel(writer, sheet_name=sheet_name, index=False)
                
                # 写入其他内容
                if other_content:
                    other_df = pd.DataFrame(other_content)
                    other_df.to_excel(writer, sheet_name="Content", index=False)
            
            # 获取文件大小
            file_size = Path(final_output_path).stat().st_size
            
            return {
                "success": True,
                "output_path": final_output_path,
                "file_size": file_size,
                "tables_count": len(tables_data),
                "message": f"成功转换Markdown到XLSX: {final_output_path}"
            }
            
        except Exception as e:
            return self.handle_error(e, "convert_to_xlsx")
    
    def extract_tables(self, soup: BeautifulSoup) -> List[Dict[str, Any]]:
        """提取HTML中的表格数据"""
        tables = []
        
        for table in soup.find_all('table'):
            table_data = []
            headers = []
            
            # 提取表头
            thead = table.find('thead')
            if thead:
                header_row = thead.find('tr')
                if header_row:
                    headers = [th.get_text(strip=True) for th in header_row.find_all(['th', 'td'])]
            
            # 提取数据行
            tbody = table.find('tbody')
            rows = tbody.find_all('tr') if tbody else table.find_all('tr')
            
            for row in rows:
                # 跳过表头行
                if row.parent == thead:
                    continue
                
                cells = [td.get_text(strip=True) for td in row.find_all(['td', 'th'])]
                if cells:
                    table_data.append(cells)
            
            # 如果没有表头，使用第一行作为表头
            if not headers and table_data:
                headers = table_data[0]
                table_data = table_data[1:]
            
            # 确保所有行的列数一致
            if headers:
                max_cols = len(headers)
                normalized_data = []
                for row in table_data:
                    normalized_row = row[:max_cols]
                    # 补齐缺失的列
                    while len(normalized_row) < max_cols:
                        normalized_row.append("")
                    normalized_data.append(normalized_row)
                
                # 添加表头
                if normalized_data:
                    tables.append({
                        'headers': headers,
                        'data': [headers] + normalized_data
                    })
        
        return tables
    
    def extract_other_content(self, soup: BeautifulSoup) -> List[Dict[str, str]]:
        """提取非表格内容"""
        content = []
        
        # 移除表格
        for table in soup.find_all('table'):
            table.decompose()
        
        # 提取标题和段落
        for element in soup.find_all(['h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'p', 'ul', 'ol', 'blockquote']):
            tag_name = element.name
            text = element.get_text(strip=True)
            
            if text:
                content.append({
                    'type': tag_name,
                    'content': text
                })
        
        return content
