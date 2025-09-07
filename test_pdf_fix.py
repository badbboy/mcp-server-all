#!/usr/bin/env python3
"""
测试PDF转换修复
"""

import sys
import os

# 添加src目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def test_pdf_conversion():
    """测试PDF转换"""
    print("测试PDF转换修复...")
    
    try:
        from excel_mcp.md_tools.md_tool_manager import MarkdownToolManager
        
        # 创建工具管理器
        manager = MarkdownToolManager()
        
        # 测试markdown内容
        test_content = """# 测试PDF转换

这是一个测试文档，用于验证PDF转换功能是否修复。

## 功能特性

- 支持中文字体
- 表格格式
- 代码块

## 表格示例

| 项目 | 状态 | 说明 |
|------|------|------|
| PDF转换 | ✅ | 已修复 |
| 中文字体 | ✅ | 支持 |
| 表格 | ✅ | 正常 |

## 代码示例

```python
def hello():
    print("Hello, PDF!")
```
"""
        
        # 测试PDF转换
        result = manager.convert("pdf", test_content, "test_pdf_fixed.pdf")
        
        if result["success"]:
            print("✅ PDF转换成功！")
            print(f"输出文件: {result['output_path']}")
            print(f"文件大小: {result['file_size']} 字节")
            return True
        else:
            print(f"❌ PDF转换失败: {result['error']}")
            return False
            
    except Exception as e:
        print(f"❌ 测试异常: {e}")
        return False

if __name__ == "__main__":
    success = test_pdf_conversion()
    if success:
        print("\n🎉 PDF转换修复成功！")
    else:
        print("\n💥 PDF转换仍有问题，需要进一步调试")
