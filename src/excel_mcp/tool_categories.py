"""
工具分类管理模块

提供工具分类和组织的功能，支持按类别分组和过滤工具。
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from enum import Enum


class ToolCategory(Enum):
    """工具主分类枚举"""
    EXCEL_OPERATIONS = "Excel Operations"
    MARKDOWN_CONVERSION = "Markdown Conversion"
    SEQUENTIAL_THINKING = "Sequential Thinking"
    DIAGRAM_GENERATION = "Diagram Generation"


class ExcelSubCategory(Enum):
    """Excel 操作子分类"""
    FORMULAS = "Formulas"
    FORMATTING = "Formatting"
    DATA_MANAGEMENT = "Data Management"
    WORKBOOK_MANAGEMENT = "Workbook Management"
    CHART_VISUALIZATION = "Chart & Visualization"
    SHEET_OPERATIONS = "Sheet Operations"
    VALIDATION = "Validation"


class MarkdownSubCategory(Enum):
    """Markdown 转换子分类"""
    DOCUMENT_FORMATS = "Document Formats"
    SPREADSHEET_FORMATS = "Spreadsheet Formats"
    DATA_FORMATS = "Data Formats"
    IMAGE_FORMATS = "Image Formats"
    PRESENTATION_FORMATS = "Presentation Formats"
    SPECIALIZED_TOOLS = "Specialized Tools"
    BATCH_OPERATIONS = "Batch Operations"
    VALIDATION_INFO = "Validation & Info"


class SequentialThinkingSubCategory(Enum):
    """顺序思维子分类"""
    THOUGHT_PROCESSING = "Thought Processing"
    ANALYSIS_SUMMARY = "Analysis & Summary"
    SESSION_MANAGEMENT = "Session Management"


class DiagramSubCategory(Enum):
    """图表生成子分类"""
    MERMAID_DIAGRAMS = "Mermaid Diagrams"


@dataclass
class ToolMetadata:
    """工具元数据"""
    name: str
    category: ToolCategory
    subcategory: Optional[str] = None
    description: str = ""
    tags: List[str] = None
    complexity: str = "medium"  # low, medium, high
    requires_auth: bool = False
    
    def __post_init__(self):
        if self.tags is None:
            self.tags = []


class ToolCategoryManager:
    """工具分类管理器"""
    
    def __init__(self):
        self.tools: Dict[str, ToolMetadata] = {}
        self._initialize_tool_categories()
    
    def _initialize_tool_categories(self):
        """初始化工具分类"""
        # Excel Operations
        self._add_excel_tools()
        # Markdown Conversion
        self._add_markdown_tools()
        # Sequential Thinking
        self._add_sequential_thinking_tools()
        # Diagram Generation
        self._add_diagram_tools()
    
    def _add_excel_tools(self):
        """添加 Excel 操作工具"""
        excel_tools = [
            ToolMetadata("apply_formula", ToolCategory.EXCEL_OPERATIONS, 
                        ExcelSubCategory.FORMULAS.value, "应用 Excel 公式到单元格"),
            ToolMetadata("validate_formula_syntax", ToolCategory.EXCEL_OPERATIONS, 
                        ExcelSubCategory.FORMULAS.value, "验证 Excel 公式语法"),
            ToolMetadata("format_range", ToolCategory.EXCEL_OPERATIONS, 
                        ExcelSubCategory.FORMATTING.value, "对单元格范围应用格式化"),
            ToolMetadata("read_data_from_excel", ToolCategory.EXCEL_OPERATIONS, 
                        ExcelSubCategory.DATA_MANAGEMENT.value, "从 Excel 工作表读取数据"),
            ToolMetadata("write_data_to_excel", ToolCategory.EXCEL_OPERATIONS, 
                        ExcelSubCategory.DATA_MANAGEMENT.value, "向 Excel 工作表写入数据"),
            ToolMetadata("create_workbook", ToolCategory.EXCEL_OPERATIONS, 
                        ExcelSubCategory.WORKBOOK_MANAGEMENT.value, "创建新的 Excel 工作簿"),
            ToolMetadata("create_worksheet", ToolCategory.EXCEL_OPERATIONS, 
                        ExcelSubCategory.WORKBOOK_MANAGEMENT.value, "在工作簿中创建新工作表"),
            ToolMetadata("create_chart", ToolCategory.EXCEL_OPERATIONS, 
                        ExcelSubCategory.CHART_VISUALIZATION.value, "在工作表中创建图表"),
            ToolMetadata("create_pivot_table", ToolCategory.EXCEL_OPERATIONS, 
                        ExcelSubCategory.CHART_VISUALIZATION.value, "创建数据透视表"),
        ]
        
        for tool in excel_tools:
            self.tools[tool.name] = tool
    
    def _add_markdown_tools(self):
        """添加 Markdown 转换工具"""
        markdown_tools = [
            ToolMetadata("convert_markdown_to_docx", ToolCategory.MARKDOWN_CONVERSION, 
                        MarkdownSubCategory.DOCUMENT_FORMATS.value, "转换为 DOCX 格式"),
            ToolMetadata("convert_markdown_to_pdf", ToolCategory.MARKDOWN_CONVERSION, 
                        MarkdownSubCategory.DOCUMENT_FORMATS.value, "转换为 PDF 格式"),
            ToolMetadata("convert_markdown_to_html", ToolCategory.MARKDOWN_CONVERSION, 
                        MarkdownSubCategory.DOCUMENT_FORMATS.value, "转换为 HTML 格式"),
            ToolMetadata("convert_markdown_to_xlsx", ToolCategory.MARKDOWN_CONVERSION, 
                        MarkdownSubCategory.SPREADSHEET_FORMATS.value, "转换为 XLSX 格式"),
            ToolMetadata("convert_markdown_to_csv", ToolCategory.MARKDOWN_CONVERSION, 
                        MarkdownSubCategory.SPREADSHEET_FORMATS.value, "转换为 CSV 格式"),
            ToolMetadata("convert_markdown_to_json", ToolCategory.MARKDOWN_CONVERSION, 
                        MarkdownSubCategory.DATA_FORMATS.value, "转换为 JSON 格式"),
            ToolMetadata("convert_markdown_to_png", ToolCategory.MARKDOWN_CONVERSION, 
                        MarkdownSubCategory.IMAGE_FORMATS.value, "转换为 PNG 格式"),
            ToolMetadata("convert_markdown_to_pptx", ToolCategory.MARKDOWN_CONVERSION, 
                        MarkdownSubCategory.PRESENTATION_FORMATS.value, "转换为 PPTX 格式"),
            ToolMetadata("batch_convert_markdown", ToolCategory.MARKDOWN_CONVERSION, 
                        MarkdownSubCategory.BATCH_OPERATIONS.value, "批量转换 Markdown"),
        ]
        
        for tool in markdown_tools:
            self.tools[tool.name] = tool
    
    def _add_sequential_thinking_tools(self):
        """添加顺序思维工具"""
        thinking_tools = [
            ToolMetadata("process_thought", ToolCategory.SEQUENTIAL_THINKING, 
                        SequentialThinkingSubCategory.THOUGHT_PROCESSING.value, "处理结构化思维"),
            ToolMetadata("generate_thinking_summary", ToolCategory.SEQUENTIAL_THINKING, 
                        SequentialThinkingSubCategory.ANALYSIS_SUMMARY.value, "生成思维过程摘要"),
            ToolMetadata("clear_thinking_history", ToolCategory.SEQUENTIAL_THINKING, 
                        SequentialThinkingSubCategory.SESSION_MANAGEMENT.value, "清除思维历史"),
            ToolMetadata("export_thinking_session", ToolCategory.SEQUENTIAL_THINKING, 
                        SequentialThinkingSubCategory.SESSION_MANAGEMENT.value, "导出思维会话"),
            ToolMetadata("import_thinking_session", ToolCategory.SEQUENTIAL_THINKING, 
                        SequentialThinkingSubCategory.SESSION_MANAGEMENT.value, "导入思维会话"),
        ]
        
        for tool in thinking_tools:
            self.tools[tool.name] = tool
    
    def _add_diagram_tools(self):
        """添加图表生成工具"""
        diagram_tools = [
            ToolMetadata("generate_mermaid_diagram", ToolCategory.DIAGRAM_GENERATION, 
                        DiagramSubCategory.MERMAID_DIAGRAMS.value, "生成 Mermaid 图表"),
        ]
        
        for tool in diagram_tools:
            self.tools[tool.name] = tool
    
    def get_tools_by_category(self, category: ToolCategory) -> List[ToolMetadata]:
        """根据分类获取工具列表"""
        return [tool for tool in self.tools.values() if tool.category == category]
    
    def get_tools_by_subcategory(self, category: ToolCategory, subcategory: str) -> List[ToolMetadata]:
        """根据子分类获取工具列表"""
        return [tool for tool in self.tools.values() 
                if tool.category == category and tool.subcategory == subcategory]
    
    def get_tool_metadata(self, tool_name: str) -> Optional[ToolMetadata]:
        """获取工具元数据"""
        return self.tools.get(tool_name)
    
    def get_all_categories(self) -> List[ToolCategory]:
        """获取所有分类"""
        return list(ToolCategory)
    
    def get_subcategories(self, category: ToolCategory) -> List[str]:
        """获取指定分类的所有子分类"""
        subcategories = set()
        for tool in self.tools.values():
            if tool.category == category and tool.subcategory:
                subcategories.add(tool.subcategory)
        return list(subcategories)
    
    def search_tools(self, query: str) -> List[ToolMetadata]:
        """搜索工具"""
        query_lower = query.lower()
        results = []
        
        for tool in self.tools.values():
            if (query_lower in tool.name.lower() or 
                query_lower in tool.description.lower() or
                any(query_lower in tag.lower() for tag in tool.tags)):
                results.append(tool)
        
        return results
    
    def get_tools_summary(self) -> Dict[str, Any]:
        """获取工具摘要统计"""
        summary = {}
        
        for category in ToolCategory:
            tools_in_category = self.get_tools_by_category(category)
            subcategories = {}
            
            for tool in tools_in_category:
                subcat = tool.subcategory or "General"
                if subcat not in subcategories:
                    subcategories[subcat] = 0
                subcategories[subcat] += 1
            
            summary[category.value] = {
                "total_tools": len(tools_in_category),
                "subcategories": subcategories
            }
        
        return summary


# 全局工具分类管理器实例
tool_category_manager = ToolCategoryManager()
