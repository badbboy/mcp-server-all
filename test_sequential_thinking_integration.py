#!/usr/bin/env python3
"""
测试 Sequential Thinking 功能集成的脚本
"""

import sys
import os
import json

# 添加项目路径到 sys.path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def test_sequential_thinking_import():
    """测试 Sequential Thinking 模块导入"""
    try:
        from excel_mcp.sequential_thinking import (
            ThoughtData, 
            ThoughtStage, 
            ThoughtStorage, 
            ThoughtAnalyzer,
            SequentialThinkingServer
        )
        print("✅ Sequential Thinking 模块导入成功")
        return True
    except ImportError as e:
        print(f"❌ Sequential Thinking 模块导入失败: {e}")
        return False

def test_thought_data_creation():
    """测试 ThoughtData 创建"""
    try:
        from excel_mcp.sequential_thinking.models import ThoughtData, ThoughtStage
        
        thought = ThoughtData(
            thought="这是一个测试思维",
            thought_number=1,
            total_thoughts=3,
            next_thought_needed=True,
            stage=ThoughtStage.PROBLEM_DEFINITION,
            tags=["测试", "验证"],
            axioms_used=["测试公理"],
            assumptions_challenged=["测试假设"]
        )
        
        print("✅ ThoughtData 创建成功")
        print(f"   思维内容: {thought.thought}")
        print(f"   阶段: {thought.stage.value}")
        print(f"   标签: {thought.tags}")
        return True
    except Exception as e:
        print(f"❌ ThoughtData 创建失败: {e}")
        return False

def test_sequential_thinking_server():
    """测试 SequentialThinkingServer 基本功能"""
    try:
        from excel_mcp.sequential_thinking.server import SequentialThinkingServer
        
        server = SequentialThinkingServer()
        
        # 测试处理思维
        result = server.process_thought(
            thought="测试思维处理功能",
            thought_number=1,
            total_thoughts=2,
            next_thought_needed=True,
            stage="Problem Definition",
            tags=["测试"],
            axioms_used=["测试公理"],
            assumptions_challenged=["测试假设"]
        )
        
        print("✅ SequentialThinkingServer 基本功能测试成功")
        print(f"   处理结果: {result.get('thoughtAnalysis', {}).get('currentThought', {}).get('stage', 'N/A')}")
        
        # 测试生成摘要
        summary = server.generate_summary()
        print("✅ 摘要生成功能测试成功")
        print(f"   摘要: {summary.get('summary', {}).get('totalThoughts', 0)} 个思维")
        
        return True
    except Exception as e:
        print(f"❌ SequentialThinkingServer 测试失败: {e}")
        return False

def test_server_integration():
    """测试服务器集成"""
    try:
        from excel_mcp.server import sequential_thinking_server
        
        # 测试服务器实例是否存在
        if sequential_thinking_server is not None:
            print("✅ Sequential Thinking 服务器集成成功")
            return True
        else:
            print("❌ Sequential Thinking 服务器集成失败")
            return False
    except Exception as e:
        print(f"❌ 服务器集成测试失败: {e}")
        return False

def main():
    """主测试函数"""
    print("开始测试 Sequential Thinking 功能集成...")
    print("=" * 50)
    
    tests = [
        ("模块导入测试", test_sequential_thinking_import),
        ("ThoughtData 创建测试", test_thought_data_creation),
        ("SequentialThinkingServer 功能测试", test_sequential_thinking_server),
        ("服务器集成测试", test_server_integration),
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
        print("🎉 所有测试通过！Sequential Thinking 功能集成成功！")
        return True
    else:
        print("⚠️  部分测试失败，请检查集成问题")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
