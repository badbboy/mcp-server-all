#!/usr/bin/env python3
"""
测试工具分类功能的脚本
"""

import sys
import os
import json

# 添加项目路径到 sys.path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def test_tool_categories_import():
    """测试工具分类模块导入"""
    try:
        from excel_mcp.tool_categories import (
            ToolCategory, 
            ToolMetadata, 
            ToolCategoryManager,
            tool_category_manager
        )
        print("✅ 工具分类模块导入成功")
        return True
    except ImportError as e:
        print(f"❌ 工具分类模块导入失败: {e}")
        return False

def test_tool_category_manager():
    """测试工具分类管理器"""
    try:
        from excel_mcp.tool_categories import tool_category_manager, ToolCategory
        
        # 测试获取所有分类
        categories = tool_category_manager.get_all_categories()
        print(f"✅ 获取所有分类成功: {[cat.value for cat in categories]}")
        
        # 测试获取工具摘要
        summary = tool_category_manager.get_tools_summary()
        print("✅ 获取工具摘要成功")
        for category, info in summary.items():
            print(f"   {category}: {info['total_tools']} 个工具")
        
        return True
    except Exception as e:
        print(f"❌ 工具分类管理器测试失败: {e}")
        return False

def test_tool_queries():
    """测试工具查询功能"""
    try:
        from excel_mcp.tool_categories import tool_category_manager, ToolCategory
        
        # 测试按分类获取工具
        excel_tools = tool_category_manager.get_tools_by_category(ToolCategory.EXCEL_OPERATIONS)
        print(f"✅ Excel 操作工具: {len(excel_tools)} 个")
        
        # 测试搜索工具
        search_results = tool_category_manager.search_tools("formula")
        print(f"✅ 搜索 'formula': {len(search_results)} 个结果")
        
        # 测试获取工具元数据
        tool_info = tool_category_manager.get_tool_metadata("apply_formula")
        if tool_info:
            print(f"✅ 获取工具信息成功: {tool_info.name} - {tool_info.description}")
        
        return True
    except Exception as e:
        print(f"❌ 工具查询测试失败: {e}")
        return False

def test_server_integration():
    """测试服务器集成"""
    try:
        from excel_mcp.server import tool_category_manager
        
        # 测试服务器实例是否存在
        if tool_category_manager is not None:
            print("✅ 工具分类管理器服务器集成成功")
            return True
        else:
            print("❌ 工具分类管理器服务器集成失败")
            return False
    except Exception as e:
        print(f"❌ 服务器集成测试失败: {e}")
        return False

def test_tool_categories_json():
    """测试工具分类 JSON 输出"""
    try:
        from excel_mcp.tool_categories import tool_category_manager
        
        # 测试获取工具摘要的 JSON 格式
        summary = tool_category_manager.get_tools_summary()
        json_output = json.dumps(summary, ensure_ascii=False, indent=2)
        
        # 验证 JSON 格式
        parsed = json.loads(json_output)
        if isinstance(parsed, dict):
            print("✅ 工具分类 JSON 输出格式正确")
            return True
        else:
            print("❌ 工具分类 JSON 输出格式错误")
            return False
    except Exception as e:
        print(f"❌ 工具分类 JSON 测试失败: {e}")
        return False

def main():
    """主测试函数"""
    print("开始测试工具分类功能...")
    print("=" * 50)
    
    tests = [
        ("模块导入测试", test_tool_categories_import),
        ("工具分类管理器测试", test_tool_category_manager),
        ("工具查询功能测试", test_tool_queries),
        ("服务器集成测试", test_server_integration),
        ("JSON 输出测试", test_tool_categories_json),
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n🧪 {test_name}")
        print("-" * 30)
        if test_func():
            passed += 1
        else:
            print(f"测试失败: {test_name}")
    
    print("\n" + "=" * 50)
    print(f"测试结果: {passed}/{total} 通过")
    
    if passed == total:
        print("🎉 所有测试通过！工具分类功能集成成功！")
        print("\n📋 功能摘要:")
        print("   ✅ 工具分类系统完整")
        print("   ✅ 分类管理器功能正常")
        print("   ✅ 工具查询功能正常")
        print("   ✅ 服务器集成成功")
        print("   ✅ JSON 输出格式正确")
        print("\n🚀 现在可以使用以下新功能:")
        print("   - get_tool_categories: 获取所有工具分类")
        print("   - get_tools_by_category: 按分类获取工具")
        print("   - search_tools: 搜索工具")
        print("   - get_tool_info: 获取工具详细信息")
        return True
    else:
        print("⚠️  部分测试失败，请检查集成问题")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
