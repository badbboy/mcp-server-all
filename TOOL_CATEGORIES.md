# Excel MCP Server 工具分类

Excel MCP Server 现在支持工具分类，帮助用户更好地组织和查找所需的功能。

## 工具分类体系

### 1. Excel Operations（Excel 操作）

#### 1.1 Formulas（公式）
- `apply_formula` - 应用 Excel 公式到单元格
- `validate_formula_syntax` - 验证 Excel 公式语法

#### 1.2 Formatting（格式化）
- `format_range` - 对单元格范围应用格式化

#### 1.3 Data Management（数据管理）
- `read_data_from_excel` - 从 Excel 工作表读取数据
- `write_data_to_excel` - 向 Excel 工作表写入数据

#### 1.4 Workbook Management（工作簿管理）
- `create_workbook` - 创建新的 Excel 工作簿
- `create_worksheet` - 在工作簿中创建新工作表
- `get_workbook_metadata` - 获取工作簿元数据

#### 1.5 Chart & Visualization（图表和可视化）
- `create_chart` - 在工作表中创建图表
- `create_pivot_table` - 创建数据透视表
- `create_table` - 创建 Excel 表格

#### 1.6 Sheet Operations（工作表操作）
- `copy_worksheet` - 复制工作表
- `delete_worksheet` - 删除工作表
- `rename_worksheet` - 重命名工作表
- `merge_cells` - 合并单元格
- `unmerge_cells` - 取消合并单元格
- `get_merged_cells` - 获取合并的单元格
- `copy_range` - 复制单元格范围
- `delete_range` - 删除单元格范围
- `insert_rows` - 插入行
- `insert_columns` - 插入列
- `delete_sheet_rows` - 删除行
- `delete_sheet_columns` - 删除列

#### 1.7 Validation（验证）
- `validate_excel_range` - 验证 Excel 范围
- `get_data_validation_info` - 获取数据验证信息

### 2. Markdown Conversion（Markdown 转换）

#### 2.1 Document Formats（文档格式）
- `convert_markdown_to_docx` - 转换为 DOCX 格式
- `convert_markdown_to_pdf` - 转换为 PDF 格式
- `convert_markdown_to_html` - 转换为 HTML 格式
- `convert_markdown_to_latex` - 转换为 LaTeX 格式
- `convert_markdown_to_rst` - 转换为 RST 格式
- `convert_markdown_to_epub` - 转换为 EPUB 格式

#### 2.2 Spreadsheet Formats（电子表格格式）
- `convert_markdown_to_xlsx` - 转换为 XLSX 格式
- `convert_markdown_to_csv` - 转换为 CSV 格式

#### 2.3 Data Formats（数据格式）
- `convert_markdown_to_json` - 转换为 JSON 格式
- `convert_markdown_to_xml` - 转换为 XML 格式

#### 2.4 Image Formats（图像格式）
- `convert_markdown_to_png` - 转换为 PNG 格式

#### 2.5 Presentation Formats（演示格式）
- `convert_markdown_to_pptx` - 转换为 PPTX 格式

#### 2.6 Specialized Tools（专用工具）
- `extract_code_blocks` - 提取代码块
- `create_linked_image` - 创建链接图像
- `clean_markdown` - 清理和格式化 Markdown
- `convert_markdown_to_html_text` - 转换为 HTML 文本格式

#### 2.7 Batch Operations（批量操作）
- `batch_convert_markdown` - 批量转换 Markdown

#### 2.8 Validation & Info（验证和信息）
- `validate_markdown_content` - 验证 Markdown 内容
- `get_available_markdown_formats` - 获取可用的 Markdown 格式

### 3. Sequential Thinking（顺序思维）

#### 3.1 Thought Processing（思维处理）
- `process_thought` - 处理结构化思维

#### 3.2 Analysis & Summary（分析和摘要）
- `generate_thinking_summary` - 生成思维过程摘要

#### 3.3 Session Management（会话管理）
- `clear_thinking_history` - 清除思维历史
- `export_thinking_session` - 导出思维会话
- `import_thinking_session` - 导入思维会话

### 4. Diagram Generation（图表生成）

#### 4.1 Mermaid Diagrams（Mermaid 图表）
- `generate_mermaid_diagram` - 生成 Mermaid 图表

### 5. System（系统工具）

#### 5.1 Tool Management（工具管理）
- `get_tool_categories` - 获取所有可用的工具分类和结构
- `get_tools_by_category` - 获取指定分类中的所有工具
- `search_tools` - 按名称、描述或标签搜索工具
- `get_tool_info` - 获取特定工具的详细信息

## 分类标识

每个工具都包含以下分类标识：

1. **主分类标签**：用方括号 `[Category Name]` 标识
2. **详细分类**：在文档字符串中指定 `Category: Main Category > Sub Category`

## 使用示例

### 按分类查找工具

当您需要特定功能时，可以按分类查找：

- **Excel 操作**：查找 `[Excel Operations]` 标签的工具
- **Markdown 转换**：查找 `[Markdown Conversion]` 标签的工具
- **顺序思维**：查找 `[Sequential Thinking]` 标签的工具
- **图表生成**：查找 `[Diagram Generation]` 标签的工具
- **系统工具**：查找 `[System]` 标签的工具

### 使用系统工具进行工具管理

#### 1. 获取所有工具分类
```json
{
  "tool": "get_tool_categories"
}
```

#### 2. 获取特定分类的工具
```json
{
  "tool": "get_tools_by_category",
  "arguments": {
    "category": "Excel Operations"
  }
}
```

#### 3. 搜索工具
```json
{
  "tool": "search_tools",
  "arguments": {
    "query": "formula"
  }
}
```

#### 4. 获取工具详细信息
```json
{
  "tool": "get_tool_info",
  "arguments": {
    "tool_name": "apply_formula"
  }
}
```

### 工具描述格式

```python
@mcp.tool()
def example_tool() -> str:
    """
    [Category Name] Tool description.
    
    Category: Main Category > Sub Category
    """
```

## 扩展分类

您可以通过以下方式扩展工具分类：

1. **添加新的主分类**：在工具描述中添加新的 `[Category Name]`
2. **添加子分类**：在 `Category:` 行中添加更详细的分类
3. **创建分类文档**：为每个分类创建详细的使用说明

这种分类系统使得 Excel MCP Server 的工具更加有序和易于使用，用户可以根据需要快速找到相关的功能。
