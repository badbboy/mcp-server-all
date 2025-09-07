#!/usr/bin/env python3
"""
测试PDF转换的中文字体支持
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from excel_mcp.md_tools.md_tool_manager import MarkdownToolManager

def test_pdf_chinese():
    """测试PDF转换的中文字体支持"""
    print("开始测试PDF转换的中文字体支持...")
    
    # 创建工具管理器
    manager = MarkdownToolManager()
    
    # 测试包含中文的Markdown内容
    test_markdown = """# 中文测试文档

这是一个包含中文内容的测试文档。

## 表格示例

| 姓名 | 年龄 | 城市 | 职业 |
|------|------|------|------|
| 张三 | 25 | 北京 | 工程师 |
| 李四 | 30 | 上海 | 设计师 |
| 王五 | 28 | 广州 | 产品经理 |

## 代码示例

```python
def hello_world():
    print("你好，世界！")
    return "Hello, 世界!"
```

## 列表

- 第一个项目
- 第二个项目
- 第三个项目

**粗体文本** 和 *斜体文本*

### 段落测试

这是一个包含中文的段落。数字123和英文ABC应该正常显示，中文也应该正常显示，不应该出现黑色方块。

### 特殊字符测试

包含各种标点符号：，。！？；：""''（）【】《》

### 混合内容测试

这是一个混合了中文、英文和数字的段落：Hello 世界 123，测试各种字符的显示效果。
"""
    
    print("测试PDF转换...")
    try:
        result = manager.convert("pdf", test_markdown, "test_chinese.pdf")
        if result["success"]:
            print(f"✓ PDF转换成功: {result['message']}")
            print(f"  文件大小: {result.get('file_size', 0)} 字节")
        else:
            print(f"✗ PDF转换失败: {result['error']}")
    except Exception as e:
        print(f"✗ PDF转换异常: {str(e)}")
    
    print("\n测试完成!")

if __name__ == "__main__":
    test_pdf_chinese()
