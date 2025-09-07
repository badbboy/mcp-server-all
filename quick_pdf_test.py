#!/usr/bin/env python3
"""
快速PDF测试
"""

import sys
import os

# 添加src目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def quick_test():
    """快速测试PDF转换"""
    print("快速PDF转换测试...")
    
    try:
        from excel_mcp.md_tools.md_to_pdf_simple import MarkdownToPdfSimpleTool
        
        # 创建简化版PDF工具
        pdf_tool = MarkdownToPdfSimpleTool()
        
        # 简单测试内容
        test_content = """# 测试标题

这是一个简单的测试文档。

## 子标题

- 列表项1
- 列表项2

**粗体文本** 和 *斜体文本*

| 列1 | 列2 |
|-----|-----|
| 数据1 | 数据2 |
"""
        
        # 测试转换
        result = pdf_tool.convert(test_content, "quick_test.pdf")
        
        if result["success"]:
            print("✅ PDF转换成功！")
            print(f"文件: {result['output_path']}")
            print(f"大小: {result['file_size']} 字节")
            return True
        else:
            print(f"❌ 转换失败: {result['error']}")
            return False
            
    except Exception as e:
        print(f"❌ 测试异常: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = quick_test()
    if success:
        print("\n🎉 PDF转换修复成功！")
    else:
        print("\n💥 仍有问题需要解决")
