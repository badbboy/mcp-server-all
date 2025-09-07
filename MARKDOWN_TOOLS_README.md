# Markdown转换工具集成说明

## 概述

本项目已成功集成了来自`md_exporter-main`的markdown转换工具，现在可以通过MCP协议将markdown内容转换为多种格式。

## 新增功能

### 支持的转换格式

- **DOCX** - Microsoft Word文档格式
- **HTML** - 网页格式，包含完整样式
- **PDF** - 便携式文档格式
- **XLSX** - Excel电子表格格式

### MCP工具接口

#### 1. 单格式转换

- `convert_markdown_to_docx(markdown_content, output_path)` - 转换为DOCX
- `convert_markdown_to_html(markdown_content, output_path)` - 转换为HTML
- `convert_markdown_to_pdf(markdown_content, output_path)` - 转换为PDF
- `convert_markdown_to_xlsx(markdown_content, output_path)` - 转换为XLSX

#### 2. 批量转换

- `batch_convert_markdown(markdown_content, formats, output_dir)` - 批量转换到多种格式

#### 3. 工具管理

- `get_available_markdown_formats()` - 获取可用的转换格式
- `validate_markdown_content(markdown_content)` - 验证markdown内容

## 使用示例

### 基本转换

```python
# 转换到DOCX
result = convert_markdown_to_docx("# Hello World\n\nThis is a test.", "output.docx")

# 转换到HTML
result = convert_markdown_to_html("# Hello World\n\nThis is a test.", "output.html")

# 转换到PDF
result = convert_markdown_to_pdf("# Hello World\n\nThis is a test.", "output.pdf")

# 转换到XLSX
result = convert_markdown_to_xlsx("# Hello World\n\nThis is a test.", "output.xlsx")
```

### 批量转换

```python
# 同时转换到多种格式
formats = ["docx", "html", "pdf", "xlsx"]
result = batch_convert_markdown("# Hello World\n\nThis is a test.", formats, "output_dir")
```

### 内容验证

```python
# 验证markdown内容
validation = validate_markdown_content("# Hello World\n\nThis is a test.")
print(validation)
```

## 技术架构

### 文件结构

```
src/excel_mcp/md_tools/
├── __init__.py
├── base_md_tool.py          # 基础工具类
├── md_to_docx.py           # DOCX转换工具
├── md_to_html.py           # HTML转换工具
├── md_to_pdf.py            # PDF转换工具
├── md_to_xlsx.py           # XLSX转换工具
└── md_tool_manager.py      # 工具管理器
```

### 核心组件

1. **BaseMarkdownTool** - 抽象基类，提供通用接口
2. **MarkdownToolManager** - 统一管理所有转换工具
3. **具体转换工具** - 实现特定格式的转换逻辑

## 依赖管理

新增的依赖包：

- `markdown` - Markdown解析和转换
- `python-docx` - DOCX文档操作
- `htmldocx` - HTML到DOCX转换
- `xhtml2pdf` - HTML到PDF转换
- `pandas` - 数据处理和Excel操作
- `beautifulsoup4` - HTML解析
- `lxml` - XML/HTML处理

## 启动方式

项目现在支持两种功能：

1. **Excel操作功能** - 原有的Excel文件操作
2. **Markdown转换功能** - 新增的文档格式转换

所有功能通过同一个MCP服务器提供，使用相同的端口和协议。

## 注意事项

1. 确保输出目录有写入权限
2. PDF转换需要系统支持中文字体
3. 大文件转换可能需要较长时间
4. 建议在转换前验证markdown内容的有效性

## 故障排除

### 常见问题

1. **依赖安装失败**
   - 使用 `pip install -r requirements.txt` 安装依赖
   - 确保Python版本 >= 3.10

2. **转换失败**
   - 检查markdown内容格式
   - 验证输出路径权限
   - 查看日志文件获取详细错误信息

3. **字体显示问题**
   - PDF和DOCX转换会自动处理中文字体
   - 如遇问题，检查系统字体安装

## 更新日志

- **v0.1.6** - 集成markdown转换工具
- 支持DOCX、HTML、PDF、XLSX格式转换
- 提供批量转换和内容验证功能
- 统一的MCP工具接口
