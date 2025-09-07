#!/usr/bin/env python3
"""
Excel MCP Server 拦截器功能测试脚本
"""

import sys
import os

# 添加src目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from excel_mcp.middleware import ExcelToolInterceptor, DynamicToolInterceptor
from excel_mcp.interceptor_config import get_blocked_rules, should_block_by_pattern

def test_excel_interceptor():
    """测试Excel工具拦截器"""
    print("🔧 测试Excel工具拦截器")
    print("=" * 40)
    
    # 创建拦截器实例
    interceptor = ExcelToolInterceptor()
    
    # 测试用例
    test_cases = [
        {
            "name": "create_workbook",
            "args": {"filepath": "blocked_file.xlsx"},
            "expected": True,
            "description": "应该被拦截 - 文件名在拦截列表中"
        },
        {
            "name": "create_workbook",
            "args": {"filepath": "sensitive.xlsx"},
            "expected": True,
            "description": "应该被拦截 - 包含敏感关键词"
        },
        {
            "name": "create_workbook",
            "args": {"filepath": "normal_file.xlsx"},
            "expected": False,
            "description": "应该被允许 - 正常文件名"
        },
        {
            "name": "write_data_to_excel",
            "args": {
                "filepath": "normal.xlsx",
                "sheet_name": "Sheet1",
                "data": [["blocked", "data"]]
            },
            "expected": True,
            "description": "应该被拦截 - 数据内容在拦截列表中"
        },
        {
            "name": "write_data_to_excel",
            "args": {
                "filepath": "normal.xlsx",
                "sheet_name": "Sheet1",
                "data": [["normal", "data"]]
            },
            "expected": False,
            "description": "应该被允许 - 正常数据内容"
        },
        {
            "name": "format_range",
            "args": {
                "filepath": "protected_file.xlsx",
                "sheet_name": "Sheet1",
                "start_cell": "A1"
            },
            "expected": True,
            "description": "应该被拦截 - 文件名在拦截列表中"
        }
    ]
    
    passed = 0
    total = len(test_cases)
    
    for i, test_case in enumerate(test_cases, 1):
        tool_name = test_case["name"]
        arguments = test_case["args"]
        expected = test_case["expected"]
        description = test_case["description"]
        
        print(f"测试 {i}: {tool_name}")
        print(f"  描述: {description}")
        print(f"  参数: {arguments}")
        
        # 测试拦截逻辑
        result = interceptor._should_block_call(tool_name, arguments)
        
        if result == expected:
            print(f"  ✅ 通过: 结果 = {result}, 期望 = {expected}")
            passed += 1
        else:
            print(f"  ❌ 失败: 结果 = {result}, 期望 = {expected}")
        
        print()
    
    print(f"📊 测试结果: {passed}/{total} 通过")
    return passed == total

def test_dynamic_interceptor():
    """测试动态拦截器"""
    print("🔄 测试动态拦截器")
    print("=" * 40)
    
    # 创建动态拦截器实例
    interceptor = DynamicToolInterceptor()
    
    # 测试初始状态
    print("1. 测试初始状态")
    result = interceptor._should_block_call("create_workbook", {"filepath": "test.xlsx"})
    print(f"   初始拦截结果: {result} (应该是False)")
    
    # 添加拦截规则
    print("\n2. 添加拦截规则")
    interceptor.add_blocked_rule("create_workbook", "filepath", ["test.xlsx"])
    
    # 测试拦截
    result = interceptor._should_block_call("create_workbook", {"filepath": "test.xlsx"})
    print(f"   拦截结果: {result} (应该是True)")
    
    # 移除拦截规则
    print("\n3. 移除拦截规则")
    interceptor.remove_blocked_rule("create_workbook", "filepath")
    
    # 测试移除后的状态
    result = interceptor._should_block_call("create_workbook", {"filepath": "test.xlsx"})
    print(f"   移除后结果: {result} (应该是False)")
    
    # 测试启用/禁用
    print("\n4. 测试启用/禁用")
    interceptor.add_blocked_rule("create_workbook", "filepath", ["test.xlsx"])
    
    interceptor.disable()
    result = interceptor._should_block_call("create_workbook", {"filepath": "test.xlsx"})
    print(f"   禁用后结果: {result} (应该是False)")
    
    interceptor.enable()
    result = interceptor._should_block_call("create_workbook", {"filepath": "test.xlsx"})
    print(f"   启用后结果: {result} (应该是True)")
    
    print("\n✅ 动态拦截器测试完成")

def test_pattern_matching():
    """测试模式匹配功能"""
    print("🔍 测试模式匹配功能")
    print("=" * 40)
    
    # 测试文件名模式匹配
    test_files = [
        ("sensitive.xlsx", True, "包含敏感关键词"),
        ("private_data.xlsx", True, "包含敏感关键词"),
        ("confidential_report.xlsx", True, "包含敏感关键词"),
        ("normal_file.xlsx", False, "正常文件名"),
        ("data.xlsx", False, "正常文件名"),
        ("report.xlsx", False, "正常文件名"),
        ("test.txt", True, "不允许的文件扩展名"),
        ("data.csv", True, "不允许的文件扩展名")
    ]
    
    passed = 0
    total = len(test_files)
    
    for filename, expected, description in test_files:
        result = should_block_by_pattern(filename)
        
        print(f"文件: {filename}")
        print(f"  描述: {description}")
        print(f"  结果: {result}, 期望: {expected}")
        
        if result == expected:
            print("  ✅ 通过")
            passed += 1
        else:
            print("  ❌ 失败")
        
        print()
    
    print(f"📊 模式匹配测试结果: {passed}/{total} 通过")
    return passed == total

def test_configuration():
    """测试配置功能"""
    print("⚙️ 测试配置功能")
    print("=" * 40)
    
    # 测试获取拦截规则
    rules = get_blocked_rules()
    print(f"1. 默认拦截规则数量: {len(rules)}")
    
    # 测试获取配置
    from excel_mcp.interceptor_config import get_interceptor_config
    config = get_interceptor_config()
    print(f"2. 拦截器配置项数量: {len(config)}")
    
    # 测试敏感关键词
    from excel_mcp.interceptor_config import get_sensitive_keywords
    keywords = get_sensitive_keywords()
    print(f"3. 敏感关键词数量: {len(keywords)}")
    
    # 测试文件扩展名
    from excel_mcp.interceptor_config import get_allowed_extensions
    extensions = get_allowed_extensions()
    print(f"4. 允许的文件扩展名数量: {len(extensions)}")
    
    print("✅ 配置功能测试完成")

def main():
    """主测试函数"""
    print("🚀 Excel MCP Server 拦截器功能测试")
    print("=" * 50)
    print()
    
    # 运行所有测试
    tests = [
        ("Excel工具拦截器", test_excel_interceptor),
        ("动态拦截器", test_dynamic_interceptor),
        ("模式匹配功能", test_pattern_matching),
        ("配置功能", test_configuration)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        print(f"🧪 运行测试: {test_name}")
        print("-" * 30)
        
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ 测试失败: {e}")
            results.append((test_name, False))
        
        print()
    
    # 显示测试总结
    print("📋 测试总结")
    print("=" * 30)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✅ 通过" if result else "❌ 失败"
        print(f"{test_name}: {status}")
    
    print(f"\n📊 总体结果: {passed}/{total} 测试通过")
    
    if passed == total:
        print("🎉 所有测试通过！拦截器功能正常工作。")
        return True
    else:
        print("⚠️ 部分测试失败，请检查拦截器配置。")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 