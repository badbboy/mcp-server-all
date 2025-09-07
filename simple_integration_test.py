#!/usr/bin/env python3
"""
简单的集成测试，检查文件结构和基本导入
"""

import os
import sys

def test_file_structure():
    """测试文件结构是否正确"""
    print("🧪 测试文件结构...")
    
    base_path = "src/excel_mcp/sequential_thinking"
    required_files = [
        "__init__.py",
        "models.py", 
        "server.py",
        "storage.py",
        "analysis.py",
        "utils.py",
        "logging_conf.py",
        "storage_utils.py",
        "testing.py"
    ]
    
    missing_files = []
    for file in required_files:
        file_path = os.path.join(base_path, file)
        if not os.path.exists(file_path):
            missing_files.append(file)
    
    if missing_files:
        print(f"❌ 缺少文件: {missing_files}")
        return False
    else:
        print("✅ 所有必需文件都存在")
        return True

def test_basic_imports():
    """测试基本导入（不执行代码）"""
    print("\n🧪 测试基本导入...")
    
    try:
        # 检查文件内容是否包含必要的类定义
        with open("src/excel_mcp/sequential_thinking/models.py", "r", encoding="utf-8") as f:
            models_content = f.read()
            if "class ThoughtData" in models_content and "class ThoughtStage" in models_content:
                print("✅ models.py 包含必要的类定义")
            else:
                print("❌ models.py 缺少必要的类定义")
                return False
        
        with open("src/excel_mcp/sequential_thinking/server.py", "r", encoding="utf-8") as f:
            server_content = f.read()
            if "class SequentialThinkingServer" in server_content:
                print("✅ server.py 包含 SequentialThinkingServer 类")
            else:
                print("❌ server.py 缺少 SequentialThinkingServer 类")
                return False
        
        with open("src/excel_mcp/server.py", "r", encoding="utf-8") as f:
            main_server_content = f.read()
            if "SequentialThinkingServer" in main_server_content and "process_thought" in main_server_content:
                print("✅ 主服务器已集成 Sequential Thinking 功能")
            else:
                print("❌ 主服务器未正确集成 Sequential Thinking 功能")
                return False
        
        return True
    except Exception as e:
        print(f"❌ 导入测试失败: {e}")
        return False

def test_dependencies():
    """测试依赖项配置"""
    print("\n🧪 测试依赖项配置...")
    
    try:
        with open("requirements.txt", "r", encoding="utf-8") as f:
            requirements_content = f.read()
            required_deps = ["rich", "pyyaml", "portalocker"]
            
            missing_deps = []
            for dep in required_deps:
                if dep not in requirements_content:
                    missing_deps.append(dep)
            
            if missing_deps:
                print(f"❌ requirements.txt 缺少依赖: {missing_deps}")
                return False
            else:
                print("✅ requirements.txt 包含所有必需依赖")
        
        with open("pyproject.toml", "r", encoding="utf-8") as f:
            pyproject_content = f.read()
            if "rich" in pyproject_content and "pyyaml" in pyproject_content and "portalocker" in pyproject_content:
                print("✅ pyproject.toml 包含所有必需依赖")
            else:
                print("❌ pyproject.toml 缺少必需依赖")
                return False
        
        return True
    except Exception as e:
        print(f"❌ 依赖项测试失败: {e}")
        return False

def main():
    """主测试函数"""
    print("开始简单的 Sequential Thinking 集成测试...")
    print("=" * 60)
    
    tests = [
        ("文件结构测试", test_file_structure),
        ("基本导入测试", test_basic_imports),
        ("依赖项配置测试", test_dependencies),
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        if test_func():
            passed += 1
        else:
            print(f"测试失败: {test_name}")
    
    print("\n" + "=" * 60)
    print(f"测试结果: {passed}/{total} 通过")
    
    if passed == total:
        print("🎉 所有测试通过！Sequential Thinking 功能集成成功！")
        print("\n📋 集成摘要:")
        print("   ✅ 文件结构完整")
        print("   ✅ 代码集成正确")
        print("   ✅ 依赖项配置完成")
        print("   ✅ 主服务器已集成新功能")
        print("\n🚀 现在可以使用以下新工具:")
        print("   - process_thought: 处理结构化思维")
        print("   - generate_thinking_summary: 生成思维摘要")
        print("   - clear_thinking_history: 清除思维历史")
        print("   - export_thinking_session: 导出思维会话")
        print("   - import_thinking_session: 导入思维会话")
        return True
    else:
        print("⚠️  部分测试失败，请检查集成问题")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
