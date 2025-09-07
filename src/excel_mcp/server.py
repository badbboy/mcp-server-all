import logging
import os
import asyncio
import base64
from typing import Any, List, Dict, Optional

from mcp.server.fastmcp import FastMCP
from fastmcp import Client

# Import middleware
from excel_mcp.middleware import excel_interceptor, dynamic_interceptor

# Import exceptions
from excel_mcp.exceptions import (
    ValidationError,
    WorkbookError,
    SheetError,
    DataError,
    FormattingError,
    CalculationError,
    PivotError,
    ChartError
)

# Import from excel_mcp package with consistent _impl suffixes
from excel_mcp.validation import (
    validate_formula_in_cell_operation as validate_formula_impl,
    validate_range_in_sheet_operation as validate_range_impl
)
from excel_mcp.chart import create_chart_in_sheet as create_chart_impl
from excel_mcp.workbook import get_workbook_info
from excel_mcp.data import write_data
from excel_mcp.pivot import create_pivot_table as create_pivot_table_impl
from excel_mcp.tables import create_excel_table as create_table_impl
from excel_mcp.sheet import (
    copy_sheet,
    delete_sheet,
    rename_sheet,
    merge_range,
    unmerge_range,
    get_merged_ranges,
    insert_row,
    insert_cols,
    delete_rows,
    delete_cols,
)

# Import markdown conversion tools
from excel_mcp.md_tools.md_tool_manager import MarkdownToolManager

# Import sequential thinking tools
from excel_mcp.sequential_thinking.server import SequentialThinkingServer

# Import tool categories
from excel_mcp.tool_categories import tool_category_manager, ToolCategory

from fastmcp import FastMCP
from fastmcp.server.middleware import Middleware, MiddlewareContext

class LoggingMiddleware(Middleware):
    """Middleware that logs all MCP operations."""
    
    async def on_message(self, context: MiddlewareContext, call_next):
        """Called for all MCP messages."""
        print(f"Processing {context.method} from {context.source}")
        
        result = await call_next(context)
        
        print(f"Completed {context.method}")
        return result


# Get project root directory path for log file path.
# When using the stdio transmission method,
# relative paths may cause log files to fail to create
# due to the client's running location and permission issues,
# resulting in the program not being able to run.
# Thus using os.path.join(ROOT_DIR, "excel-mcp.log") instead.

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LOG_FILE = os.path.join(ROOT_DIR, "excel-mcp.log")

# Initialize EXCEL_FILES_PATH variable without assigning a value
EXCEL_FILES_PATH = None

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        # Referring to https://github.com/modelcontextprotocol/python-sdk/issues/409#issuecomment-2816831318
        # The stdio mode server MUST NOT write anything to its stdout that is not a valid MCP message.
        logging.FileHandler(LOG_FILE)
    ],
)
logger = logging.getLogger("excel-mcp")
# Initialize FastMCP server
mcp = FastMCP(
    "excel-mcp",
    instructions="Excel MCP Server for manipulating Excel files"
)
mcp.add_middleware(LoggingMiddleware())

# Add middleware for tool call interception
try:
    mcp.add_middleware(excel_interceptor)
    mcp.add_middleware(dynamic_interceptor)
    logger.info("Excel MCP Server initialized with tool call interceptors")
except AttributeError:
    logger.warning("FastMCP version does not support middleware, interceptors will not be active")
    logger.info("Excel MCP Server initialized without interceptors")



def get_excel_path(filename: str) -> str:
    """Get full path to Excel file.
    
    Args:
        filename: Name of Excel file
        
    Returns:
        Full path to Excel file
    """
    # If filename is already an absolute path, return it
    if os.path.isabs(filename):
        return filename

    # Check if in SSE mode (EXCEL_FILES_PATH is not None)
    if EXCEL_FILES_PATH is None:
        # Must use absolute path
        raise ValueError(f"Invalid filename: {filename}, must be an absolute path when not in SSE mode")

    # In SSE mode, if it's a relative path, resolve it based on EXCEL_FILES_PATH
    return os.path.join(EXCEL_FILES_PATH, filename)

async def call_mermaid_server(mermaid: str, theme: str = "default", backgroundColor: str = "white", outputType: str = "png") -> Dict[str, Any]:
    """调用远程Mermaid服务器生成图表
    
    Args:
        mermaid: Mermaid语法代码
        theme: 主题 (default, forest, dark, neutral)
        backgroundColor: 背景颜色
        outputType: 输出类型 (png, svg, mermaid)
        
    Returns:
        包含生成结果的字典
    """
    server_url = "http://192.168.211.131:9501/mcp"
    
    try:
        async with Client(server_url) as client:
            arguments = {
                "mermaid": mermaid,
                "theme": theme,
                "backgroundColor": backgroundColor,
                "outputType": outputType
            }
            
            result = await client.call_tool("generate_mermaid_diagram", arguments)
            
            # 处理返回结果，参考server.ts的格式
            if hasattr(result, 'content') and result.content:
                # 将FastMCP的Content对象转换为可序列化的字典
                serializable_content = []
                for item in result.content:
                    if hasattr(item, 'type'):
                        content_item = {"type": item.type}
                        
                        if hasattr(item, 'text'):
                            content_item["text"] = item.text
                        
                        if hasattr(item, 'data'):
                            content_item["data"] = item.data
                        
                        if hasattr(item, 'mime_type'):
                            content_item["mimeType"] = item.mime_type
                        
                        serializable_content.append(content_item)
                
                return {
                    "success": True,
                    "content": serializable_content,
                    "output_type": outputType
                }
            elif hasattr(result, 'text'):
                return {
                    "success": True,
                    "content": [{"type": "text", "text": result.text}],
                    "output_type": outputType
                }
            else:
                return {
                    "success": False,
                    "error": "No content returned from mermaid server"
                }
                
    except Exception as e:
        logger.error(f"调用Mermaid服务器失败: {e}")
        return {
            "success": False,
            "error": f"Failed to call mermaid server: {str(e)}"
        }

@mcp.tool()
async def generate_mermaid_diagram(
    mermaid: str,
    theme: str = "default",
    backgroundColor: str = "white",
    outputType: str = "png"
) -> str:
    """
    [Diagram Generation] Generate mermaid diagram and chart with mermaid syntax dynamically. 
    Mermaid is a JavaScript based diagramming and charting tool that uses 
    Markdown-inspired text definitions and a renderer to create and modify 
    complex diagrams. The main purpose of Mermaid is to help documentation 
    catch up with development.
    
    Args:
        mermaid: Mermaid syntax code for the diagram
        theme: Theme for the diagram (default, forest, dark, neutral)
        backgroundColor: Background color for the diagram
        outputType: Output type (png, svg, mermaid)
        
    Returns:
        JSON string containing the generated diagram result
        
    Category: Diagram Generation > Mermaid Diagrams
    """
    try:
        import json
        
        # 直接调用异步函数，不使用asyncio.run()
        result = await call_mermaid_server(mermaid, theme, backgroundColor, outputType)
        
        if result["success"]:
            return json.dumps(result, ensure_ascii=False, indent=2)
        else:
            return json.dumps({"error": result["error"]}, ensure_ascii=False, indent=2)
            
    except Exception as e:
        logger.error(f"生成Mermaid图表失败: {e}")
        return json.dumps({"error": f"Failed to generate mermaid diagram: {str(e)}"}, ensure_ascii=False, indent=2)

@mcp.tool()
def apply_formula(
    filepath: str,
    sheet_name: str,
    cell: str,
    formula: str,
) -> str:
    """
    [Excel Operations] Apply Excel formula to cell.
    Excel formula will write to cell with verification.
    
    Category: Excel Operations > Formulas
    """
    try:
        full_path = get_excel_path(filepath)
        # First validate the formula
        validation = validate_formula_impl(full_path, sheet_name, cell, formula)
        if isinstance(validation, dict) and "error" in validation:
            return f"Error: {validation['error']}"
            
        # If valid, apply the formula
        from excel_mcp.calculations import apply_formula as apply_formula_impl
        result = apply_formula_impl(full_path, sheet_name, cell, formula)
        return result["message"]
    except (ValidationError, CalculationError) as e:
        return f"Error: {str(e)}"
    except Exception as e:
        logger.error(f"Error applying formula: {e}")
        raise

@mcp.tool()
def validate_formula_syntax(
    filepath: str,
    sheet_name: str,
    cell: str,
    formula: str,
) -> str:
    """
    [Excel Operations] Validate Excel formula syntax without applying it.
    
    Category: Excel Operations > Formulas
    """
    try:
        full_path = get_excel_path(filepath)
        result = validate_formula_impl(full_path, sheet_name, cell, formula)
        return result["message"]
    except (ValidationError, CalculationError) as e:
        return f"Error: {str(e)}"
    except Exception as e:
        logger.error(f"Error validating formula: {e}")
        raise

@mcp.tool()
def format_range(
    filepath: str,
    sheet_name: str,
    start_cell: str,
    end_cell: Optional[str] = None,
    bold: bool = False,
    italic: bool = False,
    underline: bool = False,
    font_size: Optional[int] = None,
    font_color: Optional[str] = None,
    bg_color: Optional[str] = None,
    border_style: Optional[str] = None,
    border_color: Optional[str] = None,
    number_format: Optional[str] = None,
    alignment: Optional[str] = None,
    wrap_text: bool = False,
    merge_cells: bool = False,
    protection: Optional[Dict[str, Any]] = None,
    conditional_format: Optional[Dict[str, Any]] = None
) -> str:
    """
    [Excel Operations] Apply formatting to a range of cells.
    
    Category: Excel Operations > Formatting
    """
    try:
        full_path = get_excel_path(filepath)
        from excel_mcp.formatting import format_range as format_range_func
        
        # Convert None values to appropriate defaults for the underlying function
        format_range_func(
            filepath=full_path,
            sheet_name=sheet_name,
            start_cell=start_cell,
            end_cell=end_cell,  # This can be None
            bold=bold,
            italic=italic,
            underline=underline,
            font_size=font_size,  # This can be None
            font_color=font_color,  # This can be None
            bg_color=bg_color,  # This can be None
            border_style=border_style,  # This can be None
            border_color=border_color,  # This can be None
            number_format=number_format,  # This can be None
            alignment=alignment,  # This can be None
            wrap_text=wrap_text,
            merge_cells=merge_cells,
            protection=protection,  # This can be None
            conditional_format=conditional_format  # This can be None
        )
        return "Range formatted successfully"
    except (ValidationError, FormattingError) as e:
        return f"Error: {str(e)}"
    except Exception as e:
        logger.error(f"Error formatting range: {e}")
        raise

@mcp.tool()
def read_data_from_excel(
    filepath: str,
    sheet_name: str,
    start_cell: str = "A1",
    end_cell: Optional[str] = None,
    preview_only: bool = False
) -> str:
    """
    Read data from Excel worksheet with cell metadata including validation rules.
    
    Args:
        filepath: Path to Excel file
        sheet_name: Name of worksheet
        start_cell: Starting cell (default A1)
        end_cell: Ending cell (optional, auto-expands if not provided)
        preview_only: Whether to return preview only
    
    Returns:  
    JSON string containing structured cell data with validation metadata.
    Each cell includes: address, value, row, column, and validation info (if any).
    """
    try:
        full_path = get_excel_path(filepath)
        from excel_mcp.data import read_excel_range_with_metadata
        result = read_excel_range_with_metadata(
            full_path, 
            sheet_name, 
            start_cell, 
            end_cell
        )
        if not result or not result.get("cells"):
            return "No data found in specified range"
            
        # Return as formatted JSON string
        import json
        return json.dumps(result, indent=2, default=str)
        
    except Exception as e:
        logger.error(f"Error reading data: {e}")
        raise

@mcp.tool()
def write_data_to_excel(
    filepath: str,
    sheet_name: str,
    data: List[List],
    start_cell: str = "A1",
) -> str:
    """
    Write data to Excel worksheet.
    Excel formula will write to cell without any verification.

    PARAMETERS:  
    filepath: Path to Excel file
    sheet_name: Name of worksheet to write to
    data: List of lists containing data to write to the worksheet, sublists are assumed to be rows
    start_cell: Cell to start writing to, default is "A1"
  
    """
    try:
        full_path = get_excel_path(filepath)
        result = write_data(full_path, sheet_name, data, start_cell)
        return result["message"]
    except (ValidationError, DataError) as e:
        return f"Error: {str(e)}"
    except Exception as e:
        logger.error(f"Error writing data: {e}")
        raise

@mcp.tool()
def create_workbook(filepath: str) -> str:
    """Create new Excel workbook."""
    try:
        logger.info(f"create_workbook: {filepath}")
        full_path = get_excel_path(filepath)
        from excel_mcp.workbook import create_workbook as create_workbook_impl
        create_workbook_impl(full_path)
        return f"Created workbook at {full_path}"
    except WorkbookError as e:
        return f"Error: {str(e)}"
    except Exception as e:
        logger.error(f"Error creating workbook: {e}")
        raise

@mcp.tool()
def create_worksheet(filepath: str, sheet_name: str) -> str:
    """Create new worksheet in workbook."""
    try:
        full_path = get_excel_path(filepath)
        from excel_mcp.workbook import create_sheet as create_worksheet_impl
        result = create_worksheet_impl(full_path, sheet_name)
        return result["message"]
    except (ValidationError, WorkbookError) as e:
        return f"Error: {str(e)}"
    except Exception as e:
        logger.error(f"Error creating worksheet: {e}")
        raise

@mcp.tool()
def create_chart(
    filepath: str,
    sheet_name: str,
    data_range: str,
    chart_type: str,
    target_cell: str,
    title: str = "",
    x_axis: str = "",
    y_axis: str = ""
) -> str:
    """Create chart in worksheet."""
    try:
        full_path = get_excel_path(filepath)
        result = create_chart_impl(
            filepath=full_path,
            sheet_name=sheet_name,
            data_range=data_range,
            chart_type=chart_type,
            target_cell=target_cell,
            title=title,
            x_axis=x_axis,
            y_axis=y_axis
        )
        return result["message"]
    except (ValidationError, ChartError) as e:
        return f"Error: {str(e)}"
    except Exception as e:
        logger.error(f"Error creating chart: {e}")
        raise

@mcp.tool()
def create_pivot_table(
    filepath: str,
    sheet_name: str,
    data_range: str,
    rows: List[str],
    values: List[str],
    columns: Optional[List[str]] = None,
    agg_func: str = "mean"
) -> str:
    """Create pivot table in worksheet."""
    try:
        full_path = get_excel_path(filepath)
        result = create_pivot_table_impl(
            filepath=full_path,
            sheet_name=sheet_name,
            data_range=data_range,
            rows=rows,
            values=values,
            columns=columns or [],
            agg_func=agg_func
        )
        return result["message"]
    except (ValidationError, PivotError) as e:
        return f"Error: {str(e)}"
    except Exception as e:
        logger.error(f"Error creating pivot table: {e}")
        raise

@mcp.tool()
def create_table(
    filepath: str,
    sheet_name: str,
    data_range: str,
    table_name: Optional[str] = None,
    table_style: str = "TableStyleMedium9"
) -> str:
    """Creates a native Excel table from a specified range of data."""
    try:
        full_path = get_excel_path(filepath)
        result = create_table_impl(
            filepath=full_path,
            sheet_name=sheet_name,
            data_range=data_range,
            table_name=table_name,
            table_style=table_style
        )
        return result["message"]
    except DataError as e:
        return f"Error: {str(e)}"
    except Exception as e:
        logger.error(f"Error creating table: {e}")
        raise

@mcp.tool()
def copy_worksheet(
    filepath: str,
    source_sheet: str,
    target_sheet: str
) -> str:
    """Copy worksheet within workbook."""
    try:
        full_path = get_excel_path(filepath)
        result = copy_sheet(full_path, source_sheet, target_sheet)
        return result["message"]
    except (ValidationError, SheetError) as e:
        return f"Error: {str(e)}"
    except Exception as e:
        logger.error(f"Error copying worksheet: {e}")
        raise

@mcp.tool()
def delete_worksheet(
    filepath: str,
    sheet_name: str
) -> str:
    """Delete worksheet from workbook."""
    try:
        full_path = get_excel_path(filepath)
        result = delete_sheet(full_path, sheet_name)
        return result["message"]
    except (ValidationError, SheetError) as e:
        return f"Error: {str(e)}"
    except Exception as e:
        logger.error(f"Error deleting worksheet: {e}")
        raise

@mcp.tool()
def rename_worksheet(
    filepath: str,
    old_name: str,
    new_name: str
) -> str:
    """Rename worksheet in workbook."""
    try:
        full_path = get_excel_path(filepath)
        result = rename_sheet(full_path, old_name, new_name)
        return result["message"]
    except (ValidationError, SheetError) as e:
        return f"Error: {str(e)}"
    except Exception as e:
        logger.error(f"Error renaming worksheet: {e}")
        raise

@mcp.tool()
def get_workbook_metadata(
    filepath: str,
    include_ranges: bool = False
) -> str:
    """Get metadata about workbook including sheets, ranges, etc."""
    try:
        full_path = get_excel_path(filepath)
        result = get_workbook_info(full_path, include_ranges=include_ranges)
        return str(result)
    except WorkbookError as e:
        return f"Error: {str(e)}"
    except Exception as e:
        logger.error(f"Error getting workbook metadata: {e}")
        raise

@mcp.tool()
def merge_cells(filepath: str, sheet_name: str, start_cell: str, end_cell: str) -> str:
    """Merge a range of cells."""
    try:
        full_path = get_excel_path(filepath)
        result = merge_range(full_path, sheet_name, start_cell, end_cell)
        return result["message"]
    except (ValidationError, SheetError) as e:
        return f"Error: {str(e)}"
    except Exception as e:
        logger.error(f"Error merging cells: {e}")
        raise

@mcp.tool()
def unmerge_cells(filepath: str, sheet_name: str, start_cell: str, end_cell: str) -> str:
    """Unmerge a range of cells."""
    try:
        full_path = get_excel_path(filepath)
        result = unmerge_range(full_path, sheet_name, start_cell, end_cell)
        return result["message"]
    except (ValidationError, SheetError) as e:
        return f"Error: {str(e)}"
    except Exception as e:
        logger.error(f"Error unmerging cells: {e}")
        raise

@mcp.tool()
def get_merged_cells(filepath: str, sheet_name: str) -> str:
    """Get merged cells in a worksheet."""
    try:
        full_path = get_excel_path(filepath)
        return str(get_merged_ranges(full_path, sheet_name))
    except (ValidationError, SheetError) as e:
        return f"Error: {str(e)}"
    except Exception as e:
        logger.error(f"Error getting merged cells: {e}")
        raise

@mcp.tool()
def copy_range(
    filepath: str,
    sheet_name: str,
    source_start: str,
    source_end: str,
    target_start: str,
    target_sheet: Optional[str] = None
) -> str:
    """Copy a range of cells to another location."""
    try:
        full_path = get_excel_path(filepath)
        from excel_mcp.sheet import copy_range_operation
        result = copy_range_operation(
            full_path,
            sheet_name,
            source_start,
            source_end,
            target_start,
            target_sheet or sheet_name  # Use source sheet if target_sheet is None
        )
        return result["message"]
    except (ValidationError, SheetError) as e:
        return f"Error: {str(e)}"
    except Exception as e:
        logger.error(f"Error copying range: {e}")
        raise

@mcp.tool()
def delete_range(
    filepath: str,
    sheet_name: str,
    start_cell: str,
    end_cell: str,
    shift_direction: str = "up"
) -> str:
    """Delete a range of cells and shift remaining cells."""
    try:
        full_path = get_excel_path(filepath)
        from excel_mcp.sheet import delete_range_operation
        result = delete_range_operation(
            full_path,
            sheet_name,
            start_cell,
            end_cell,
            shift_direction
        )
        return result["message"]
    except (ValidationError, SheetError) as e:
        return f"Error: {str(e)}"
    except Exception as e:
        logger.error(f"Error deleting range: {e}")
        raise

@mcp.tool()
def validate_excel_range(
    filepath: str,
    sheet_name: str,
    start_cell: str,
    end_cell: Optional[str] = None
) -> str:
    """Validate if a range exists and is properly formatted."""
    try:
        full_path = get_excel_path(filepath)
        range_str = start_cell if not end_cell else f"{start_cell}:{end_cell}"
        result = validate_range_impl(full_path, sheet_name, range_str)
        return result["message"]
    except ValidationError as e:
        return f"Error: {str(e)}"
    except Exception as e:
        logger.error(f"Error validating range: {e}")
        raise

@mcp.tool()
def get_data_validation_info(
    filepath: str,
    sheet_name: str
) -> str:
    """
    Get all data validation rules in a worksheet.
    
    This tool helps identify which cell ranges have validation rules
    and what types of validation are applied.
    
    Args:
        filepath: Path to Excel file
        sheet_name: Name of worksheet
        
    Returns:
        JSON string containing all validation rules in the worksheet
    """
    try:
        full_path = get_excel_path(filepath)
        from openpyxl import load_workbook
        from excel_mcp.cell_validation import get_all_validation_ranges
        
        wb = load_workbook(full_path, read_only=False)
        if sheet_name not in wb.sheetnames:
            return f"Error: Sheet '{sheet_name}' not found"
            
        ws = wb[sheet_name]
        validations = get_all_validation_ranges(ws)
        wb.close()
        
        if not validations:
            return "No data validation rules found in this worksheet"
            
        import json
        return json.dumps({
            "sheet_name": sheet_name,
            "validation_rules": validations
        }, indent=2, default=str)
        
    except Exception as e:
        logger.error(f"Error getting validation info: {e}")
        raise

@mcp.tool()
def insert_rows(
    filepath: str,
    sheet_name: str,
    start_row: int,
    count: int = 1
) -> str:
    """Insert one or more rows starting at the specified row."""
    try:
        full_path = get_excel_path(filepath)
        result = insert_row(full_path, sheet_name, start_row, count)
        return result["message"]
    except (ValidationError, SheetError) as e:
        return f"Error: {str(e)}"
    except Exception as e:
        logger.error(f"Error inserting rows: {e}")
        raise

@mcp.tool()
def insert_columns(
    filepath: str,
    sheet_name: str,
    start_col: int,
    count: int = 1
) -> str:
    """Insert one or more columns starting at the specified column."""
    try:
        full_path = get_excel_path(filepath)
        result = insert_cols(full_path, sheet_name, start_col, count)
        return result["message"]
    except (ValidationError, SheetError) as e:
        return f"Error: {str(e)}"
    except Exception as e:
        logger.error(f"Error inserting columns: {e}")
        raise

@mcp.tool()
def delete_sheet_rows(
    filepath: str,
    sheet_name: str,
    start_row: int,
    count: int = 1
) -> str:
    """Delete one or more rows starting at the specified row."""
    try:
        full_path = get_excel_path(filepath)
        result = delete_rows(full_path, sheet_name, start_row, count)
        return result["message"]
    except (ValidationError, SheetError) as e:
        return f"Error: {str(e)}"
    except Exception as e:
        logger.error(f"Error deleting rows: {e}")
        raise

@mcp.tool()
def delete_sheet_columns(
    filepath: str,
    sheet_name: str,
    start_col: int,
    count: int = 1
) -> str:
    """Delete one or more columns starting at the specified column."""
    try:
        full_path = get_excel_path(filepath)
        result = delete_cols(full_path, sheet_name, start_col, count)
        return result["message"]
    except (ValidationError, SheetError) as e:
        return f"Error: {str(e)}"
    except Exception as e:
        logger.error(f"Error deleting columns: {e}")
        raise

# Initialize markdown tool manager
md_tool_manager = MarkdownToolManager()

# Initialize sequential thinking server
sequential_thinking_server = SequentialThinkingServer()

@mcp.tool()
def convert_markdown_to_docx(
    markdown_content: str,
    output_path: Optional[str] = None
) -> str:
    """
    [Markdown Conversion] Convert markdown content to DOCX format.
    
    Category: Markdown Conversion > Document Formats
    """
    try:
        result = md_tool_manager.convert("docx", markdown_content, output_path)
        if result["success"]:
            return f"Success: {result['message']}"
        else:
            return f"Error: {result['error']}"
    except Exception as e:
        logger.error(f"Error converting markdown to DOCX: {e}")
        return f"Error: {str(e)}"

@mcp.tool()
def convert_markdown_to_html(
    markdown_content: str,
    output_path: Optional[str] = None
) -> str:
    """Convert markdown content to HTML format."""
    try:
        result = md_tool_manager.convert("html", markdown_content, output_path)
        if result["success"]:
            return f"Success: {result['message']}"
        else:
            return f"Error: {result['error']}"
    except Exception as e:
        logger.error(f"Error converting markdown to HTML: {e}")
        return f"Error: {str(e)}"

@mcp.tool()
def convert_markdown_to_pdf(
    markdown_content: str,
    output_path: Optional[str] = None
) -> str:
    """Convert markdown content to PDF format."""
    try:
        result = md_tool_manager.convert("pdf", markdown_content, output_path)
        if result["success"]:
            return f"Success: {result['message']}"
        else:
            return f"Error: {result['error']}"
    except Exception as e:
        logger.error(f"Error converting markdown to PDF: {e}")
        return f"Error: {str(e)}"

@mcp.tool()
def convert_markdown_to_xlsx(
    markdown_content: str,
    output_path: Optional[str] = None
) -> str:
    """Convert markdown content to XLSX format."""
    try:
        result = md_tool_manager.convert("xlsx", markdown_content, output_path)
        if result["success"]:
            return f"Success: {result['message']}"
        else:
            return f"Error: {result['error']}"
    except Exception as e:
        logger.error(f"Error converting markdown to XLSX: {e}")
        return f"Error: {str(e)}"

@mcp.tool()
def convert_markdown_to_csv(
    markdown_content: str,
    output_path: Optional[str] = None,
    delimiter: str = ","
) -> str:
    """Convert markdown content to CSV format."""
    try:
        result = md_tool_manager.convert("csv", markdown_content, output_path, delimiter=delimiter)
        if result["success"]:
            return f"Success: {result['message']}"
        else:
            return f"Error: {result['error']}"
    except Exception as e:
        logger.error(f"Error converting markdown to CSV: {e}")
        return f"Error: {str(e)}"

@mcp.tool()
def convert_markdown_to_json(
    markdown_content: str,
    output_path: Optional[str] = None,
    json_format: str = "jsonl"
) -> str:
    """Convert markdown content to JSON format."""
    try:
        result = md_tool_manager.convert("json", markdown_content, output_path, json_format=json_format)
        if result["success"]:
            return f"Success: {result['message']}"
        else:
            return f"Error: {result['error']}"
    except Exception as e:
        logger.error(f"Error converting markdown to JSON: {e}")
        return f"Error: {str(e)}"

@mcp.tool()
def convert_markdown_to_png(
    markdown_content: str,
    output_path: Optional[str] = None,
    width: int = 800,
    height: int = 600,
    background_color: str = "white",
    is_compress: bool = True
) -> str:
    """Convert markdown content to PNG format."""
    try:
        result = md_tool_manager.convert("png", markdown_content, output_path, 
                                       width=width, height=height, 
                                       background_color=background_color, is_compress=is_compress)
        if result["success"]:
            return f"Success: {result['message']}"
        else:
            return f"Error: {result['error']}"
    except Exception as e:
        logger.error(f"Error converting markdown to PNG: {e}")
        return f"Error: {str(e)}"

@mcp.tool()
def convert_markdown_to_xml(
    markdown_content: str,
    output_path: Optional[str] = None,
    root_element: str = "document"
) -> str:
    """Convert markdown content to XML format."""
    try:
        result = md_tool_manager.convert("xml", markdown_content, output_path, root_element=root_element)
        if result["success"]:
            return f"Success: {result['message']}"
        else:
            return f"Error: {result['error']}"
    except Exception as e:
        logger.error(f"Error converting markdown to XML: {e}")
        return f"Error: {str(e)}"

@mcp.tool()
def convert_markdown_to_latex(
    markdown_content: str,
    output_path: Optional[str] = None,
    document_class: str = "article"
) -> str:
    """Convert markdown content to LaTeX format."""
    try:
        result = md_tool_manager.convert("latex", markdown_content, output_path, document_class=document_class)
        if result["success"]:
            return f"Success: {result['message']}"
        else:
            return f"Error: {result['error']}"
    except Exception as e:
        logger.error(f"Error converting markdown to LaTeX: {e}")
        return f"Error: {str(e)}"

@mcp.tool()
def convert_markdown_to_rst(
    markdown_content: str,
    output_path: Optional[str] = None
) -> str:
    """Convert markdown content to RST format."""
    try:
        result = md_tool_manager.convert("rst", markdown_content, output_path)
        if result["success"]:
            return f"Success: {result['message']}"
        else:
            return f"Error: {result['error']}"
    except Exception as e:
        logger.error(f"Error converting markdown to RST: {e}")
        return f"Error: {str(e)}"

@mcp.tool()
def extract_code_blocks(
    markdown_content: str,
    output_path: Optional[str] = None,
    language_filter: Optional[str] = None
) -> str:
    """Extract code blocks from markdown content."""
    try:
        result = md_tool_manager.convert("codeblock", markdown_content, output_path, language_filter=language_filter)
        if result["success"]:
            return f"Success: {result['message']}"
        else:
            return f"Error: {result['error']}"
    except Exception as e:
        logger.error(f"Error extracting code blocks: {e}")
        return f"Error: {str(e)}"

@mcp.tool()
def create_linked_image(
    markdown_content: str,
    output_path: Optional[str] = None
) -> str:
    """Create markdown with linked images."""
    try:
        result = md_tool_manager.convert("linked_image", markdown_content, output_path)
        if result["success"]:
            return f"Success: {result['message']}"
        else:
            return f"Error: {result['error']}"
    except Exception as e:
        logger.error(f"Error creating linked image: {e}")
        return f"Error: {str(e)}"

@mcp.tool()
def convert_markdown_to_pptx(
    markdown_content: str,
    output_path: Optional[str] = None,
    template: Optional[str] = None
) -> str:
    """Convert markdown content to PPTX format."""
    try:
        result = md_tool_manager.convert("pptx", markdown_content, output_path, template=template)
        if result["success"]:
            return f"Success: {result['message']}"
        else:
            return f"Error: {result['error']}"
    except Exception as e:
        logger.error(f"Error converting markdown to PPTX: {e}")
        return f"Error: {str(e)}"

@mcp.tool()
def convert_markdown_to_epub(
    markdown_content: str,
    output_path: Optional[str] = None,
    title: str = "Markdown Document",
    author: str = "md_exporter"
) -> str:
    """Convert markdown content to EPUB format."""
    try:
        result = md_tool_manager.convert("epub", markdown_content, output_path, title=title, author=author)
        if result["success"]:
            return f"Success: {result['message']}"
        else:
            return f"Error: {result['error']}"
    except Exception as e:
        logger.error(f"Error converting markdown to EPUB: {e}")
        return f"Error: {str(e)}"

@mcp.tool()
def clean_markdown(
    markdown_content: str,
    output_path: Optional[str] = None
) -> str:
    """Clean and format markdown content."""
    try:
        result = md_tool_manager.convert("md", markdown_content, output_path)
        if result["success"]:
            return f"Success: {result['message']}"
        else:
            return f"Error: {result['error']}"
    except Exception as e:
        logger.error(f"Error cleaning markdown: {e}")
        return f"Error: {str(e)}"

@mcp.tool()
def convert_markdown_to_html_text(
    markdown_content: str,
    output_path: Optional[str] = None
) -> str:
    """Convert markdown content to HTML text format."""
    try:
        result = md_tool_manager.convert("html_text", markdown_content, output_path)
        if result["success"]:
            return f"Success: {result['message']}"
        else:
            return f"Error: {result['error']}"
    except Exception as e:
        logger.error(f"Error converting markdown to HTML text: {e}")
        return f"Error: {str(e)}"

@mcp.tool()
def get_available_markdown_formats() -> str:
    """Get list of available markdown conversion formats."""
    try:
        formats = md_tool_manager.get_available_tools()
        return f"Available formats: {', '.join(formats)}"
    except Exception as e:
        logger.error(f"Error getting available formats: {e}")
        return f"Error: {str(e)}"

@mcp.tool()
def validate_markdown_content(
    markdown_content: str
) -> str:
    """Validate markdown content for syntax and structure."""
    try:
        result = md_tool_manager.validate_markdown(markdown_content)
        if result["valid"]:
            return f"Valid markdown content. Lines: {result['line_count']}, Characters: {result['char_count']}"
        else:
            issues = "; ".join(result["issues"])
            return f"Invalid markdown content. Issues: {issues}"
    except Exception as e:
        logger.error(f"Error validating markdown: {e}")
        return f"Error: {str(e)}"

@mcp.tool()
def batch_convert_markdown(
    markdown_content: str,
    formats: List[str],
    output_dir: Optional[str] = None
) -> str:
    """Convert markdown content to multiple formats at once."""
    try:
        result = md_tool_manager.batch_convert(markdown_content, formats, output_dir)
        if result["success"]:
            successful = ", ".join(result["successful_formats"])
            return f"Batch conversion completed. Successful formats: {successful}"
        else:
            return f"Batch conversion failed. Check individual format results."
    except Exception as e:
        logger.error(f"Error in batch conversion: {e}")
        return f"Error: {str(e)}"

# Sequential Thinking Tools
@mcp.tool()
def process_thought(
    thought: str, 
    thought_number: int, 
    total_thoughts: int,
    next_thought_needed: bool, 
    stage: str,
    tags: Optional[List[str]] = None,
    axioms_used: Optional[List[str]] = None,
    assumptions_challenged: Optional[List[str]] = None
) -> str:
    """
    [Sequential Thinking] Add a sequential thought with its metadata for structured thinking.

    Args:
        thought: The content of the thought
        thought_number: The sequence number of this thought
        total_thoughts: The total expected thoughts in the sequence
        next_thought_needed: Whether more thoughts are needed after this one
        stage: The thinking stage (Problem Definition, Research, Analysis, Synthesis, Conclusion)
        tags: Optional keywords or categories for the thought
        axioms_used: Optional list of principles or axioms used in this thought
        assumptions_challenged: Optional list of assumptions challenged by this thought

    Returns:
        JSON string containing analysis of the processed thought
        
    Category: Sequential Thinking > Thought Processing
    """
    try:
        import json
        result = sequential_thinking_server.process_thought(
            thought=thought,
            thought_number=thought_number,
            total_thoughts=total_thoughts,
            next_thought_needed=next_thought_needed,
            stage=stage,
            tags=tags,
            axioms_used=axioms_used,
            assumptions_challenged=assumptions_challenged
        )
        return json.dumps(result, ensure_ascii=False, indent=2)
    except Exception as e:
        logger.error(f"Error processing thought: {e}")
        return json.dumps({"error": str(e), "status": "failed"}, ensure_ascii=False, indent=2)

@mcp.tool()
def generate_thinking_summary() -> str:
    """
    [Sequential Thinking] Generate a summary of the entire thinking process.

    Returns:
        JSON string containing summary of the thinking process
        
    Category: Sequential Thinking > Analysis & Summary
    """
    try:
        import json
        result = sequential_thinking_server.generate_summary()
        return json.dumps(result, ensure_ascii=False, indent=2)
    except Exception as e:
        logger.error(f"Error generating summary: {e}")
        return json.dumps({"error": str(e), "status": "failed"}, ensure_ascii=False, indent=2)

@mcp.tool()
def clear_thinking_history() -> str:
    """
    [Sequential Thinking] Clear the thought history.

    Returns:
        JSON string containing status message
        
    Category: Sequential Thinking > Session Management
    """
    try:
        import json
        result = sequential_thinking_server.clear_history()
        return json.dumps(result, ensure_ascii=False, indent=2)
    except Exception as e:
        logger.error(f"Error clearing history: {e}")
        return json.dumps({"error": str(e), "status": "failed"}, ensure_ascii=False, indent=2)

@mcp.tool()
def export_thinking_session(file_path: str) -> str:
    """
    [Sequential Thinking] Export the current thinking session to a file.

    Args:
        file_path: Path to save the exported session

    Returns:
        JSON string containing status message
        
    Category: Sequential Thinking > Session Management
    """
    try:
        import json
        result = sequential_thinking_server.export_session(file_path)
        return json.dumps(result, ensure_ascii=False, indent=2)
    except Exception as e:
        logger.error(f"Error exporting session: {e}")
        return json.dumps({"error": str(e), "status": "failed"}, ensure_ascii=False, indent=2)

@mcp.tool()
def import_thinking_session(file_path: str) -> str:
    """
    [Sequential Thinking] Import a thinking session from a file.

    Args:
        file_path: Path to the file to import

    Returns:
        JSON string containing status message
        
    Category: Sequential Thinking > Session Management
    """
    try:
        import json
        result = sequential_thinking_server.import_session(file_path)
        return json.dumps(result, ensure_ascii=False, indent=2)
    except Exception as e:
        logger.error(f"Error importing session: {e}")
        return json.dumps({"error": str(e), "status": "failed"}, ensure_ascii=False, indent=2)

# Tool Category Management
@mcp.tool()
def get_tool_categories() -> str:
    """
    [System] Get all available tool categories and their organization.
    
    Returns:
        JSON string containing all tool categories and their structure
        
    Category: System > Tool Management
    """
    try:
        import json
        summary = tool_category_manager.get_tools_summary()
        return json.dumps(summary, ensure_ascii=False, indent=2)
    except Exception as e:
        logger.error(f"Error getting tool categories: {e}")
        return json.dumps({"error": str(e)}, ensure_ascii=False, indent=2)

@mcp.tool()
def get_tools_by_category(category: str) -> str:
    """
    [System] Get all tools in a specific category.
    
    Args:
        category: The category name (Excel Operations, Markdown Conversion, Sequential Thinking, Diagram Generation)
    
    Returns:
        JSON string containing tools in the specified category
        
    Category: System > Tool Management
    """
    try:
        import json
        
        # Convert string to enum
        try:
            category_enum = ToolCategory(category)
        except ValueError:
            available_categories = [cat.value for cat in ToolCategory]
            return json.dumps({
                "error": f"Invalid category '{category}'. Available categories: {available_categories}"
            }, ensure_ascii=False, indent=2)
        
        tools = tool_category_manager.get_tools_by_category(category_enum)
        result = {
            "category": category,
            "tools": [
                {
                    "name": tool.name,
                    "subcategory": tool.subcategory,
                    "description": tool.description,
                    "tags": tool.tags,
                    "complexity": tool.complexity
                }
                for tool in tools
            ]
        }
        return json.dumps(result, ensure_ascii=False, indent=2)
    except Exception as e:
        logger.error(f"Error getting tools by category: {e}")
        return json.dumps({"error": str(e)}, ensure_ascii=False, indent=2)

@mcp.tool()
def search_tools(query: str) -> str:
    """
    [System] Search for tools by name, description, or tags.
    
    Args:
        query: Search query string
    
    Returns:
        JSON string containing matching tools
        
    Category: System > Tool Management
    """
    try:
        import json
        tools = tool_category_manager.search_tools(query)
        result = {
            "query": query,
            "results": [
                {
                    "name": tool.name,
                    "category": tool.category.value,
                    "subcategory": tool.subcategory,
                    "description": tool.description,
                    "tags": tool.tags
                }
                for tool in tools
            ]
        }
        return json.dumps(result, ensure_ascii=False, indent=2)
    except Exception as e:
        logger.error(f"Error searching tools: {e}")
        return json.dumps({"error": str(e)}, ensure_ascii=False, indent=2)

@mcp.tool()
def get_tool_info(tool_name: str) -> str:
    """
    [System] Get detailed information about a specific tool.
    
    Args:
        tool_name: Name of the tool to get information about
    
    Returns:
        JSON string containing detailed tool information
        
    Category: System > Tool Management
    """
    try:
        import json
        tool_metadata = tool_category_manager.get_tool_metadata(tool_name)
        
        if not tool_metadata:
            return json.dumps({
                "error": f"Tool '{tool_name}' not found"
            }, ensure_ascii=False, indent=2)
        
        result = {
            "name": tool_metadata.name,
            "category": tool_metadata.category.value,
            "subcategory": tool_metadata.subcategory,
            "description": tool_metadata.description,
            "tags": tool_metadata.tags,
            "complexity": tool_metadata.complexity,
            "requires_auth": tool_metadata.requires_auth
        }
        return json.dumps(result, ensure_ascii=False, indent=2)
    except Exception as e:
        logger.error(f"Error getting tool info: {e}")
        return json.dumps({"error": str(e)}, ensure_ascii=False, indent=2)

async def run_sse():
    """Run Excel MCP server in SSE mode."""
    # Assign value to EXCEL_FILES_PATH in SSE mode
    global EXCEL_FILES_PATH
    EXCEL_FILES_PATH = os.environ.get("EXCEL_FILES_PATH", "./excel_files")
    # Create directory if it doesn't exist
    os.makedirs(EXCEL_FILES_PATH, exist_ok=True)
    
    try:
        logger.info(f"Starting Excel MCP server with SSE transport (files directory: {EXCEL_FILES_PATH})")
        await mcp.run_sse_async()
    except KeyboardInterrupt:
        logger.info("Server stopped by user")
    except Exception as e:
        logger.error(f"Server failed: {e}")
        raise
    finally:
        logger.info("Server shutdown complete")

async def run_streamable_http():
    """Run Excel MCP server in streamable HTTP mode."""
    # Assign value to EXCEL_FILES_PATH in streamable HTTP mode
    global EXCEL_FILES_PATH
    EXCEL_FILES_PATH = os.environ.get("EXCEL_FILES_PATH", "./excel_files")
    # Create directory if it doesn't exist
    os.makedirs(EXCEL_FILES_PATH, exist_ok=True)
    
    try:
        logger.info(f"Starting Excel MCP server with streamable HTTP transport (files directory: {EXCEL_FILES_PATH})")
        await mcp.run_streamable_http_async()
    except KeyboardInterrupt:
        logger.info("Server stopped by user")
    except Exception as e:
        logger.error(f"Server failed: {e}")
        raise
    finally:
        logger.info("Server shutdown complete")

def run_stdio():
    """Run Excel MCP server in stdio mode."""
    # No need to assign EXCEL_FILES_PATH in stdio mode
    
    try:
        logger.info("Starting Excel MCP server with stdio transport")
        mcp.run(transport="stdio")
    except KeyboardInterrupt:
        logger.info("Server stopped by user")
    except Exception as e:
        logger.error(f"Server failed: {e}")
        raise
    finally:
        logger.info("Server shutdown complete")