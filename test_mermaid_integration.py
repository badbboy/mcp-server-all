#!/usr/bin/env python3
"""
测试Excel MCP Server的Mermaid集成功能
"""

import sys
import os
import asyncio
import json

# 添加src目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

# 直接导入函数，而不是MCP工具
from excel_mcp.server import call_mermaid_server

async def test_mermaid_integration():
    """测试Mermaid集成功能"""
    
    print("🔧 测试Excel MCP Server的Mermaid集成功能")
    print("=" * 60)
    
    # 测试用例
    test_cases = [
        {
            "name": "流程图测试",
            "mermaid": """flowchart TD
    A[开始] --> B{条件判断}
    B -->|是| C[执行操作]
    B -->|否| D[结束]
    C --> E[完成]""",
            "theme": "default",
            "backgroundColor": "white",
            "outputType": "png"
        },
        {
            "name": "序列图测试",
            "mermaid": """sequenceDiagram
    participant A as 用户
    participant B as 系统
    participant C as 数据库
    
    A->>B: 发送请求
    B->>C: 查询数据
    C-->>B: 返回结果
    B-->>A: 响应请求""",
            "theme": "forest",
            "backgroundColor": "white",
            "outputType": "svg"
        },
        {
            "name": "甘特图测试",
            "mermaid": """gantt
    title 项目计划
    dateFormat  YYYY-MM-DD
    section 设计阶段
    需求分析    :done, des1, 2024-01-01, 2024-01-05
    系统设计    :active, des2, 2024-01-06, 2024-01-15
    section 开发阶段
    编码实现    :des3, 2024-01-16, 2024-01-30
    测试验证    :des4, 2024-02-01, 2024-02-10""",
            "theme": "dark",
            "backgroundColor": "black",
            "outputType": "png"
        },
        {
            "name": "饼图测试",
            "mermaid": """pie title 销售分布
    "产品A" : 30
    "产品B" : 25
    "产品C" : 20
    "产品D" : 15
    "其他" : 10""",
            "theme": "neutral",
            "backgroundColor": "white",
            "outputType": "mermaid"
        }
    ]
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n📋 测试 {i}: {test_case['name']}")
        print("-" * 40)
        
        try:
            # 直接调用call_mermaid_server函数
            result = await call_mermaid_server(
                mermaid=test_case['mermaid'],
                theme=test_case['theme'],
                backgroundColor=test_case['backgroundColor'],
                outputType=test_case['outputType']
            )
            
            # 处理返回结果
            if result["success"]:
                print(f"✅ 成功生成图表")
                print(f"   输出类型: {result.get('output_type', 'unknown')}")
                
                if 'content' in result:
                    content = result['content']
                    if isinstance(content, list) and len(content) > 0:
                        first_item = content[0]
                        if 'type' in first_item:
                            print(f"   内容类型: {first_item['type']}")
                            
                            if first_item['type'] == 'text':
                                text = first_item.get('text', '')
                                if len(text) > 100:
                                    print(f"   文本内容: {text[:100]}...")
                                else:
                                    print(f"   文本内容: {text}")
                            elif first_item['type'] == 'image':
                                data = first_item.get('data', '')
                                mime_type = first_item.get('mimeType', 'unknown')
                                print(f"   图片类型: {mime_type}")
                                print(f"   数据长度: {len(data)} 字符")
            else:
                print(f"❌ 错误: {result.get('error', 'Unknown error')}")
                
        except Exception as e:
            print(f"❌ 调用失败: {e}")
        
        print()

async def test_mermaid_error_handling():
    """测试错误处理"""
    
    print("\n🔍 测试错误处理")
    print("=" * 40)
    
    # 测试无效的Mermaid语法
    print("测试1: 无效的Mermaid语法")
    try:
        result = await call_mermaid_server(
            mermaid="invalid mermaid syntax",
            theme="default",
            backgroundColor="white",
            outputType="png"
        )
        
        if not result["success"]:
            print(f"✅ 正确处理错误: {result.get('error', 'Unknown error')}")
        else:
            print(f"❌ 未正确处理错误")
            
    except Exception as e:
        print(f"❌ 异常: {e}")
    
    # 测试无效的输出类型
    print("\n测试2: 无效的输出类型")
    try:
        result = await call_mermaid_server(
            mermaid="graph TD\nA-->B",
            theme="default",
            backgroundColor="white",
            outputType="invalid"
        )
        
        if not result["success"]:
            print(f"✅ 正确处理错误: {result.get('error', 'Unknown error')}")
        else:
            print(f"❌ 未正确处理错误")
            
    except Exception as e:
        print(f"❌ 异常: {e}")

async def main():
    """主函数"""
    print("🚀 Excel MCP Server Mermaid集成测试")
    print("=" * 60)
    
    # 运行基本功能测试
    await test_mermaid_integration()
    
    # 运行错误处理测试
    await test_mermaid_error_handling()
    
    print("\n✅ 测试完成")

if __name__ == "__main__":
    asyncio.run(main()) 