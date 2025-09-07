"""
Markdown工具管理器
统一管理所有markdown转换工具
"""

import logging
from typing import Dict, List, Any, Optional
from pathlib import Path

from .base_md_tool import BaseMarkdownTool
from .md_to_docx import MarkdownToDocxTool
from .md_to_html import MarkdownToHtmlTool
from .md_to_pdf import MarkdownToPdfTool
from .md_to_pdf_simple import MarkdownToPdfSimpleTool
from .md_to_pdf_enhanced import MarkdownToPdfEnhancedTool
from .md_to_xlsx import MarkdownToXlsxTool
from .md_to_csv import MarkdownToCsvTool
from .md_to_json import MarkdownToJsonTool
from .md_to_png import MarkdownToPngTool
from .md_to_xml import MarkdownToXmlTool
from .md_to_latex import MarkdownToLatexTool
from .md_to_rst import MarkdownToRstTool
from .md_to_codeblock import MarkdownToCodeblockTool
from .md_to_linked_image import MarkdownToLinkedImageTool
from .md_to_pptx import MarkdownToPptxTool
from .md_to_epub import MarkdownToEpubTool
from .md_to_md import MarkdownToMarkdownTool
from .md_to_html_text import MarkdownToHtmlTextTool


class MarkdownToolManager:
    """Markdown工具管理器"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.tools: Dict[str, BaseMarkdownTool] = {}
        self._initialize_tools()
    
    def _initialize_tools(self):
        """初始化所有可用的转换工具"""
        try:
            # 注册所有转换工具
            self.register_tool("docx", MarkdownToDocxTool())
            self.register_tool("html", MarkdownToHtmlTool())
            
            # 尝试注册PDF工具，优先使用增强版
            try:
                # self.register_tool("pdf", MarkdownToPdfEnhancedTool())
                # self.logger.info("使用增强版PDF转换工具")
                self.register_tool("pdf", MarkdownToPdfTool())
                self.logger.info("使用标准PDF转换工具")
            except Exception as e:
                self.logger.warning(f"增强版PDF工具初始化失败，尝试标准版: {e}")
                try:
                    self.register_tool("pdf", MarkdownToPdfTool())
                    self.logger.info("使用标准PDF转换工具")
                except Exception as e2:
                    self.logger.warning(f"标准PDF工具初始化失败，使用简化版: {e2}")
                    self.register_tool("pdf", MarkdownToPdfSimpleTool())
            
            self.register_tool("xlsx", MarkdownToXlsxTool())
            self.register_tool("csv", MarkdownToCsvTool())
            self.register_tool("json", MarkdownToJsonTool())
            self.register_tool("png", MarkdownToPngTool())
            self.register_tool("xml", MarkdownToXmlTool())
            self.register_tool("latex", MarkdownToLatexTool())
            self.register_tool("rst", MarkdownToRstTool())
            self.register_tool("codeblock", MarkdownToCodeblockTool())
            self.register_tool("linked_image", MarkdownToLinkedImageTool())
            self.register_tool("pptx", MarkdownToPptxTool())
            self.register_tool("epub", MarkdownToEpubTool())
            self.register_tool("md", MarkdownToMarkdownTool())
            self.register_tool("html_text", MarkdownToHtmlTextTool())
            
            self.logger.info(f"成功初始化 {len(self.tools)} 个markdown转换工具")
        except Exception as e:
            self.logger.error(f"初始化markdown转换工具失败: {e}")
    
    def register_tool(self, name: str, tool: BaseMarkdownTool):
        """注册转换工具"""
        self.tools[name] = tool
        self.logger.debug(f"注册工具: {name} -> {tool.__class__.__name__}")
    
    def get_tool(self, name: str) -> Optional[BaseMarkdownTool]:
        """获取指定的转换工具"""
        return self.tools.get(name.lower())
    
    def get_available_tools(self) -> List[str]:
        """获取所有可用的工具名称"""
        return list(self.tools.keys())
    
    def get_tool_info(self, name: str) -> Dict[str, Any]:
        """获取工具信息"""
        tool = self.get_tool(name)
        if not tool:
            return {"error": f"工具 '{name}' 不存在"}
        
        return {
            "name": name,
            "class": tool.__class__.__name__,
            "supported_extensions": getattr(tool, 'supported_extensions', []),
            "output_extension": getattr(tool, 'output_extension', ''),
            "description": tool.__doc__ or "无描述"
        }
    
    def convert(self, target_format: str, markdown_content: str, output_path: Optional[str] = None, **kwargs) -> Dict[str, Any]:
        """
        使用指定工具转换markdown内容
        
        Args:
            target_format: 目标格式 (docx, html, pdf, xlsx等)
            markdown_content: markdown内容
            output_path: 输出路径
            **kwargs: 其他参数
            
        Returns:
            转换结果
        """
        tool = self.get_tool(target_format)
        if not tool:
            return {
                "success": False,
                "error": f"不支持的转换格式: {target_format}",
                "available_formats": self.get_available_tools()
            }
        
        try:
            self.logger.info(f"开始转换到 {target_format} 格式")
            result = tool.convert(markdown_content, output_path, **kwargs)
            return result
        except Exception as e:
            self.logger.error(f"转换失败: {e}")
            return {
                "success": False,
                "error": f"转换失败: {str(e)}",
                "format": target_format
            }
    
    def batch_convert(self, markdown_content: str, formats: List[str], output_dir: Optional[str] = None) -> Dict[str, Any]:
        """
        批量转换到多种格式
        
        Args:
            markdown_content: markdown内容
            formats: 目标格式列表
            output_dir: 输出目录（如果为None，将使用md_files目录）
            
        Returns:
            批量转换结果
        """
        results = {}
        
        for format_name in formats:
            # 如果指定了输出目录，使用指定目录；否则让工具使用默认的md_files目录
            if output_dir:
                output_path = Path(output_dir) / f"output.{format_name}"
                result = self.convert(format_name, markdown_content, str(output_path))
            else:
                # 不指定路径，让工具使用默认的md_files目录
                result = self.convert(format_name, markdown_content, None)
            
            results[format_name] = result
        
        return {
            "success": any(r.get("success", False) for r in results.values()),
            "results": results,
            "total_formats": len(formats),
            "successful_formats": [f for f, r in results.items() if r.get("success", False)]
        }
    
    def validate_markdown(self, markdown_content: str) -> Dict[str, Any]:
        """验证markdown内容"""
        if not markdown_content or not isinstance(markdown_content, str):
            return {"valid": False, "error": "内容为空或类型错误"}
        
        if len(markdown_content.strip()) == 0:
            return {"valid": False, "error": "内容为空"}
        
        # 基本markdown语法检查
        issues = []
        
        # 检查标题语法
        lines = markdown_content.split('\n')
        for i, line in enumerate(lines, 1):
            stripped = line.strip()
            if stripped.startswith('#'):
                if len(stripped) > 7:  # 标题级别不能超过6
                    issues.append(f"第{i}行: 标题级别过深")
        
        return {
            "valid": len(issues) == 0,
            "issues": issues,
            "line_count": len(lines),
            "char_count": len(markdown_content)
        }
