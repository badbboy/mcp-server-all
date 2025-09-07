#!/usr/bin/env python3
"""
测试md_files目录集成功能
验证所有md_to_*工具都能正确使用md_files目录
"""

import os
import sys
import logging
from pathlib import Path

# 添加src目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from excel_mcp.md_tools.md_tool_manager import MarkdownToolManager

# 设置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_md_files_integration():
    """测试md_files目录集成"""
    
    # 测试用的Markdown内容
    test_markdown = """# 测试文档

这是一个测试文档，用于验证md_files目录集成功能。

## 功能列表

- 支持多种格式转换
- 统一输出到md_files目录
- 自动创建目录结构

## 表格示例

| 格式 | 扩展名 | 状态 |
|------|--------|------|
| Word | .docx | ✅ |
| PDF | .pdf | ✅ |
| HTML | .html | ✅ |
| Excel | .xlsx | ✅ |

## 代码示例

```python
def hello_world():
    print("Hello, World!")
```

> 这是一个引用块，用于测试格式转换。
"""

    # 初始化工具管理器
    manager = MarkdownToolManager()
    
    # 测试格式列表
    test_formats = ['html', 'pdf', 'docx', 'xlsx', 'md', 'latex']
    
    print("🚀 开始测试md_files目录集成...")
    print(f"📁 项目根目录: {Path(__file__).parent}")
    
    # 检查md_files目录是否存在
    md_files_dir = Path(__file__).parent / 'md_files'
    print(f"📂 md_files目录: {md_files_dir}")
    
    if not md_files_dir.exists():
        print("⚠️  md_files目录不存在，将在首次转换时自动创建")
    else:
        print("✅ md_files目录已存在")
    
    # 测试单个格式转换
    print("\n🔧 测试单个格式转换...")
    for format_name in test_formats:
        print(f"\n📝 测试 {format_name} 格式转换...")
        try:
            result = manager.convert(format_name, test_markdown)
            if result.get('success'):
                output_path = result.get('output_path', '未知')
                print(f"✅ {format_name} 转换成功: {output_path}")
                
                # 验证文件是否在md_files目录中
                if 'md_files' in str(output_path):
                    print(f"✅ 文件已正确保存到md_files目录")
                else:
                    print(f"⚠️  文件未保存到md_files目录: {output_path}")
            else:
                print(f"❌ {format_name} 转换失败: {result.get('error', '未知错误')}")
        except Exception as e:
            print(f"❌ {format_name} 转换异常: {e}")
    
    # 测试批量转换
    print("\n🔄 测试批量转换...")
    try:
        batch_result = manager.batch_convert(test_markdown, ['html', 'pdf', 'docx'])
        if batch_result.get('success'):
            print("✅ 批量转换成功")
            successful_formats = batch_result.get('successful_formats', [])
            print(f"📊 成功转换的格式: {successful_formats}")
            
            # 检查结果中的文件路径
            for format_name, result in batch_result.get('results', {}).items():
                if result.get('success'):
                    output_path = result.get('output_path', '未知')
                    if 'md_files' in str(output_path):
                        print(f"✅ {format_name} 批量转换文件已保存到md_files目录")
                    else:
                        print(f"⚠️  {format_name} 批量转换文件未保存到md_files目录")
        else:
            print("❌ 批量转换失败")
    except Exception as e:
        print(f"❌ 批量转换异常: {e}")
    
    # 列出md_files目录中的文件
    print("\n📋 md_files目录内容:")
    if md_files_dir.exists():
        files = list(md_files_dir.glob('*'))
        if files:
            for file in files:
                size = file.stat().st_size
                print(f"  📄 {file.name} ({size} bytes)")
        else:
            print("  📭 目录为空")
    else:
        print("  ❌ 目录不存在")
    
    print("\n🎉 测试完成!")

if __name__ == "__main__":
    test_md_files_integration()
