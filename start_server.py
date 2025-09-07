#!/usr/bin/env python3
"""
启动脚本 - 测试markdown工具集成
"""

import sys
import os
import asyncio

# 添加src目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def test_markdown_integration():
    """测试markdown工具集成"""
    print("测试Markdown工具集成...")
    
    try:
        # 测试导入
        from excel_mcp.md_tools.md_tool_manager import MarkdownToolManager
        print("✓ Markdown工具管理器导入成功")
        
        # 创建管理器
        manager = MarkdownToolManager()
        print(f"✓ 工具管理器初始化成功，可用工具: {manager.get_available_tools()}")
        
        # 测试简单转换
        test_content = "# Hello World\n\nThis is a test."
        result = manager.convert("html", test_content)
        
        if result["success"]:
            print("✓ HTML转换测试成功")
        else:
            print(f"✗ HTML转换测试失败: {result['error']}")
        
        return True
        
    except Exception as e:
        print(f"✗ Markdown工具集成测试失败: {e}")
        return False

def main():
    """主函数"""
    print("=" * 50)
    print("Excel MCP Server with Markdown Tools")
    print("=" * 50)
    
    # 测试集成
    if test_markdown_integration():
        print("\n🎉 Markdown工具集成成功！")
        print("\n现在您可以启动服务器：")
        print("1. stdio模式: python start_server.py stdio")
        print("2. HTTP模式: python start_server.py http")
        print("3. 测试模式: python test_markdown_integration.py")
        
        # 如果提供了参数，启动相应模式
        if len(sys.argv) > 1:
            mode = sys.argv[1].lower()
            if mode == "stdio":
                print("\n启动stdio模式...")
                from excel_mcp.server import run_stdio
                run_stdio()
            elif mode == "http":
                print("\n启动HTTP模式...")
                from excel_mcp.server import run_streamable_http
                asyncio.run(run_streamable_http())
            else:
                print(f"未知模式: {mode}")
    else:
        print("\n❌ Markdown工具集成失败，请检查错误信息")
        return 1
    
    return 0

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
