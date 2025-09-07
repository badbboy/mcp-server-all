"""
Markdown转XML工具
基于md_exporter-main的MarkdownToXmlTool实现
"""

import logging
from typing import Dict, Any, Optional
import xml.etree.ElementTree as ET
from xml.dom import minidom
import pandas as pd

from .base_md_tool import BaseMarkdownTool
from .md_to_csv import TableParser

logger = logging.getLogger(__name__)

class MarkdownToXmlTool(BaseMarkdownTool):
    """Markdown转XML工具"""
    
    def __init__(self):
        super().__init__()
        self.supported_extensions = ['.xml']
        self.output_extension = '.xml'
    
    def convert(self, markdown_content: str, output_path: Optional[str] = None, **kwargs) -> Dict[str, Any]:
        """
        转换Markdown内容到XML格式
        
        Args:
            markdown_content: Markdown内容
            output_path: 输出文件路径
            **kwargs: 其他参数，包括root_element等
            
        Returns:
            转换结果字典
        """
        try:
            if not self.validate_input(markdown_content):
                return {
                    "success": False,
                    "error": "无效的Markdown内容"
                }
            
            # 获取根元素名称
            root_element = kwargs.get('root_element', 'document')
            
            # 解析Markdown中的表格
            tables = TableParser.parse_md_to_tables(markdown_content)
            
            if not tables:
                return {
                    "success": False,
                    "error": "Markdown内容中没有找到表格"
                }
            
            # 创建XML根元素
            root = ET.Element(root_element)
            
            # 添加元数据
            metadata = ET.SubElement(root, "metadata")
            ET.SubElement(metadata, "source").text = "markdown"
            ET.SubElement(metadata, "total_tables").text = str(len(tables))
            
            # 转换每个表格
            for i, table in enumerate(tables):
                table_elem = ET.SubElement(root, "table")
                table_elem.set("id", str(i + 1))
                
                # 添加表头
                headers = table.columns.tolist()
                header_elem = ET.SubElement(table_elem, "header")
                for header in headers:
                    col_elem = ET.SubElement(header_elem, "column")
                    col_elem.text = str(header)
                
                # 添加数据行
                data_elem = ET.SubElement(table_elem, "data")
                for _, row in table.iterrows():
                    row_elem = ET.SubElement(data_elem, "row")
                    for header in headers:
                        cell_elem = ET.SubElement(row_elem, "cell")
                        cell_elem.set("column", str(header))
                        cell_elem.text = str(row[header]) if pd.notna(row[header]) else ""
            
            # 格式化XML
            rough_string = ET.tostring(root, encoding='unicode')
            reparsed = minidom.parseString(rough_string)
            pretty_xml = reparsed.toprettyxml(indent="  ")
            
            # 移除空行
            lines = [line for line in pretty_xml.split('\n') if line.strip()]
            formatted_xml = '\n'.join(lines)
            
            # 确定输出文件名
            filename = output_path or "output.xml"
            if not filename.endswith('.xml'):
                filename += '.xml'
            
            # 确保输出目录存在
            if output_path:
                self.ensure_output_directory(filename)
            
            # 保存文件
            if output_path:
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write(formatted_xml)
            
            return {
                "success": True,
                "message": f"成功转换 {len(tables)} 个表格为XML格式",
                "filename": filename,
                "content": formatted_xml,
                "total_tables": len(tables)
            }
            
        except Exception as e:
            return self.handle_error(e, "XML转换")
