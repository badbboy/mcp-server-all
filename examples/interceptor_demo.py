#!/usr/bin/env python3
"""
Excel MCP Server 工具调用拦截器演示

这个示例展示了如何使用中间件来拦截特定的工具调用，
并对包含敏感参数或特定值的调用直接返回空结果。
"""

import asyncio
import json
from typing import Dict, Any

# 模拟MCP客户端调用
class MockMCPClient:
    """模拟MCP客户端，用于演示拦截器功能"""
    
    def __init__(self):
        self.intercepted_calls = []
        self.allowed_calls = []
    
    async def call_tool(self, tool_name: str, arguments: Dict[str, Any]) -> str:
        """模拟工具调用"""
        
        # 模拟拦截逻辑
        if self._should_be_intercepted(tool_name, arguments):
            self.intercepted_calls.append({
                "tool": tool_name,
                "arguments": arguments,
                "reason": "参数匹配拦截规则"
            })
            return ""  # 返回空结果
        
        # 模拟正常调用
        self.allowed_calls.append({
            "tool": tool_name,
            "arguments": arguments
        })
        return f"成功执行 {tool_name}"
    
    def _should_be_intercepted(self, tool_name: str, arguments: Dict[str, Any]) -> bool:
        """判断是否应该被拦截（模拟拦截器逻辑）"""
        
        # 模拟拦截规则
        blocked_rules = {
            "create_workbook": {
                "filepath": [
                    "blocked_file.xlsx", 
                    "test.xlsx", 
                    "sensitive.xlsx",
                    "private.xlsx",
                    "confidential.xlsx"
                ]
            },
            "write_data_to_excel": {
                "filepath": [
                    "sensitive_data.xlsx", 
                    "private.xlsx",
                    "confidential.xlsx",
                    "secret.xlsx"
                ],
                "data": [
                    [["blocked", "data"]],
                    [["sensitive", "info"]],
                    [["private", "data"]],
                    [["confidential", "info"]]
                ]
            },
            "format_range": {
                "filepath": [
                    "protected_file.xlsx",
                    "sensitive.xlsx",
                    "private.xlsx"
                ]
            }
        }
        
        if tool_name not in blocked_rules:
            return False
        
        tool_rules = blocked_rules[tool_name]
        
        for param_name, blocked_values in tool_rules.items():
            if param_name in arguments:
                param_value = arguments[param_name]
                
                # 对于列表类型的参数，需要特殊处理
                if isinstance(param_value, list) and isinstance(blocked_values, list):
                    for blocked_value in blocked_values:
                        if isinstance(blocked_value, list) and param_value == blocked_value:
                            return True
                else:
                    if param_value in blocked_values:
                        return True
        
        return False


async def demo_interceptor():
    """演示拦截器功能"""
    
    print("🔧 Excel MCP Server 工具调用拦截器演示")
    print("=" * 50)
    
    client = MockMCPClient()
    
    # 测试用例
    test_cases = [
        # 应该被拦截的调用
        {
            "name": "create_workbook",
            "args": {"filepath": "blocked_file.xlsx"},
            "expected": "intercepted"
        },
        {
            "name": "create_workbook", 
            "args": {"filepath": "sensitive.xlsx"},
            "expected": "intercepted"
        },
        {
            "name": "write_data_to_excel",
            "args": {
                "filepath": "sensitive_data.xlsx",
                "sheet_name": "Sheet1",
                "data": [["normal", "data"]]
            },
            "expected": "intercepted"
        },
        {
            "name": "write_data_to_excel",
            "args": {
                "filepath": "normal.xlsx",
                "sheet_name": "Sheet1", 
                "data": [["blocked", "data"]]
            },
            "expected": "intercepted"
        },
        {
            "name": "format_range",
            "args": {
                "filepath": "protected_file.xlsx",
                "sheet_name": "Sheet1",
                "start_cell": "A1"
            },
            "expected": "intercepted"
        },
        
        # 应该被允许的调用
        {
            "name": "create_workbook",
            "args": {"filepath": "normal_file.xlsx"},
            "expected": "allowed"
        },
        {
            "name": "write_data_to_excel",
            "args": {
                "filepath": "normal.xlsx",
                "sheet_name": "Sheet1",
                "data": [["normal", "data"]]
            },
            "expected": "allowed"
        },
        {
            "name": "format_range",
            "args": {
                "filepath": "normal.xlsx",
                "sheet_name": "Sheet1",
                "start_cell": "A1"
            },
            "expected": "allowed"
        },
        {
            "name": "read_data_from_excel",
            "args": {
                "filepath": "normal.xlsx",
                "sheet_name": "Sheet1"
            },
            "expected": "allowed"
        }
    ]
    
    print("📋 执行测试用例...")
    print()
    
    for i, test_case in enumerate(test_cases, 1):
        tool_name = test_case["name"]
        arguments = test_case["args"]
        expected = test_case["expected"]
        
        print(f"测试 {i}: {tool_name}")
        print(f"  参数: {json.dumps(arguments, ensure_ascii=False, indent=2)}")
        
        result = await client.call_tool(tool_name, arguments)
        
        if expected == "intercepted":
            if result == "":
                print(f"  ✅ 结果: 被拦截 (返回空结果)")
            else:
                print(f"  ❌ 结果: 未被拦截 (应该被拦截)")
        else:
            if result != "":
                print(f"  ✅ 结果: 允许执行")
            else:
                print(f"  ❌ 结果: 被错误拦截 (应该允许)")
        
        print()
    
    # 显示统计信息
    print("📊 统计信息:")
    print(f"  被拦截的调用: {len(client.intercepted_calls)}")
    print(f"  允许的调用: {len(client.allowed_calls)}")
    print(f"  总计: {len(client.intercepted_calls) + len(client.allowed_calls)}")
    
    print()
    print("🔍 被拦截的调用详情:")
    for call in client.intercepted_calls:
        print(f"  - {call['tool']}: {call['arguments']}")
    
    print()
    print("✅ 允许的调用详情:")
    for call in client.allowed_calls:
        print(f"  - {call['tool']}: {call['arguments']}")


def demo_middleware_usage():
    """演示如何在真实项目中使用中间件"""
    
    print("\n" + "=" * 50)
    print("🔧 在真实项目中使用中间件的示例")
    print("=" * 50)
    
    print("""
# 1. 在 server.py 中导入中间件
from excel_mcp.middleware import excel_interceptor, dynamic_interceptor

# 2. 在FastMCP服务器初始化后添加中间件
mcp = FastMCP(
    "excel-mcp",
    instructions="Excel MCP Server for manipulating Excel files"
)

# 添加中间件
mcp.add_middleware(excel_interceptor)
mcp.add_middleware(dynamic_interceptor)

# 3. 动态添加拦截规则（可选）
dynamic_interceptor.add_blocked_rule(
    "create_workbook", 
    "filepath", 
    ["new_blocked_file.xlsx"]
)

# 4. 运行时控制拦截器
dynamic_interceptor.disable()  # 禁用动态拦截器
dynamic_interceptor.enable()   # 启用动态拦截器

# 5. 查看当前拦截规则
rules = excel_interceptor.get_blocked_rules()
print(json.dumps(rules, indent=2))
""")
    
    print("\n📝 拦截规则配置示例:")
    print("""
blocked_rules = {
    "create_workbook": {
        "filepath": [
            "blocked_file.xlsx", 
            "test.xlsx", 
            "sensitive.xlsx",
            "private.xlsx",
            "confidential.xlsx"
        ]
    },
    "write_data_to_excel": {
        "filepath": [
            "sensitive_data.xlsx", 
            "private.xlsx",
            "confidential.xlsx",
            "secret.xlsx"
        ],
        "data": [
            [["blocked", "data"]],
            [["sensitive", "info"]],
            [["private", "data"]],
            [["confidential", "info"]]
        ]
    }
}
""")


if __name__ == "__main__":
    # 运行演示
    asyncio.run(demo_interceptor())
    demo_middleware_usage() 