#!/usr/bin/env python3
"""
测试Markdown转换工具集成
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from excel_mcp.md_tools.md_tool_manager import MarkdownToolManager

def test_markdown_tools():
    """测试Markdown转换工具"""
    print("开始测试Markdown转换工具集成...")
    
    # 创建工具管理器
    manager = MarkdownToolManager()
    
    # 获取可用工具
    available_tools = manager.get_available_tools()
    print(f"可用工具: {available_tools}")
    
    # 测试Markdown内容
    test_markdown = """# 测试文档

这是一个测试Markdown文档。

## 表格示例

| 姓名 | 年龄 | 城市 |
|------|------|------|
| 张三 | 25 | 北京 |
| 李四 | 30 | 上海 |
| 王五 | 28 | 广州 |

## 代码示例

```python
def hello_world():
    print("Hello, World!")
```

## 列表

- 项目1
- 项目2
- 项目3

**粗体文本** 和 *斜体文本*
"""
    
    # 测试各种转换
    test_formats = ['html', 'csv', 'json', 'xml', 'latex', 'rst']
    
    for format_name in test_formats:
        if format_name in available_tools:
            print(f"\n测试 {format_name} 转换...")
            try:
                result = manager.convert(format_name, test_markdown)
                if result["success"]:
                    print(f"✓ {format_name} 转换成功: {result['message']}")
                else:
                    print(f"✗ {format_name} 转换失败: {result['error']}")
            except Exception as e:
                print(f"✗ {format_name} 转换异常: {str(e)}")
        else:
            print(f"⚠ {format_name} 工具不可用")
    
    # 测试代码块提取
    print(f"\n测试代码块提取...")
    try:
        result = manager.convert("codeblock", test_markdown)
        if result["success"]:
            print(f"✓ 代码块提取成功: {result['message']}")
        else:
            print(f"✗ 代码块提取失败: {result['error']}")
    except Exception as e:
        print(f"✗ 代码块提取异常: {str(e)}")
    
    # 测试Markdown清理
    print(f"\n测试Markdown清理...")
    try:
        result = manager.convert("md", test_markdown)
        if result["success"]:
            print(f"✓ Markdown清理成功: {result['message']}")
        else:
            print(f"✗ Markdown清理失败: {result['error']}")
    except Exception as e:
        print(f"✗ Markdown清理异常: {str(e)}")
    
    print("\n测试完成!")

if __name__ == "__main__":
    test_markdown_tools()