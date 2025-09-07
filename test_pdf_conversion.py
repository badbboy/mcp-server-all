#!/usr/bin/env python3
"""
测试更新后的PDF转换功能
验证与md_exporter-main使用相同的xhtml2pdf工具
"""

import sys
import os
from pathlib import Path

# 添加src目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from excel_mcp.md_tools.md_to_pdf import MarkdownToPdfTool
from excel_mcp.md_tools.utils.md_utils import MarkdownUtils


def test_markdown_to_pdf():
    """测试Markdown转PDF功能"""
    print("开始测试Markdown转PDF功能...")
    
    # 测试内容
    test_markdown = """# 测试文档

这是一个测试文档，包含中文字符。

## 功能特性

- 支持中文显示
- 使用xhtml2pdf工具
- 与md_exporter-main保持一致

### 代码示例

```python
def hello_world():
    print("Hello, 世界!")
```

### 表格测试

| 列1 | 列2 | 列3 |
|-----|-----|-----|
| 数据1 | 数据2 | 数据3 |
| 中文 | English | 日本語 |

> 这是一个引用块

**粗体文本** 和 *斜体文本*
"""
    
    # 创建转换工具实例
    pdf_tool = MarkdownToPdfTool()
    
    # 测试转换
    output_path = "test_output.pdf"
    result = pdf_tool.convert(test_markdown, output_path)
    
    print(f"转换结果: {result}")
    
    if result["success"]:
        print(f"✅ PDF转换成功: {result['output_path']}")
        print(f"文件大小: {result['file_size']} 字节")
        
        # 检查文件是否存在
        if Path(output_path).exists():
            print(f"✅ 输出文件已创建: {output_path}")
        else:
            print(f"❌ 输出文件未找到: {output_path}")
    else:
        print(f"❌ PDF转换失败: {result.get('error', '未知错误')}")


def test_markdown_utils():
    """测试MarkdownUtils功能"""
    print("\n开始测试MarkdownUtils功能...")
    
    # 测试中文字符检测
    chinese_text = "这是中文文本"
    english_text = "This is English text"
    japanese_text = "これは日本語のテキストです"
    
    print(f"'{chinese_text}' 包含中文: {MarkdownUtils.contains_chinese(chinese_text)}")
    print(f"'{english_text}' 包含中文: {MarkdownUtils.contains_chinese(english_text)}")
    print(f"'{japanese_text}' 包含日文: {MarkdownUtils.contains_japanese(japanese_text)}")
    
    # 测试HTML转换
    test_md = "# 标题\n\n这是**粗体**文本。"
    html = MarkdownUtils.convert_markdown_to_html(test_md)
    print(f"HTML转换结果:\n{html}")


if __name__ == "__main__":
    try:
        test_markdown_utils()
        test_markdown_to_pdf()
        print("\n🎉 所有测试完成!")
    except Exception as e:
        print(f"\n❌ 测试过程中出现错误: {e}")
        import traceback
        traceback.print_exc()
