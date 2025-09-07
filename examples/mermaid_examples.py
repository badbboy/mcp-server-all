#!/usr/bin/env python3
"""
Excel MCP Server Mermaid集成使用示例
"""

import sys
import os
import json

# 添加src目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from excel_mcp.server import generate_mermaid_diagram

def example_flowchart():
    """流程图示例"""
    print("📊 流程图示例")
    print("-" * 30)
    
    mermaid_code = """flowchart TD
    A[开始] --> B{用户是否登录?}
    B -->|是| C[显示主页]
    B -->|否| D[跳转到登录页]
    C --> E[用户操作]
    D --> F[用户登录]
    F --> G{登录成功?}
    G -->|是| C
    G -->|否| H[显示错误信息]
    H --> D
    E --> I[结束]"""
    
    result = generate_mermaid_diagram(
        mermaid=mermaid_code,
        theme="forest",
        backgroundColor="white",
        outputType="png"
    )
    
    print("✅ 流程图生成成功")
    print(f"结果: {result[:200]}...")

def example_sequence_diagram():
    """序列图示例"""
    print("\n📋 序列图示例")
    print("-" * 30)
    
    mermaid_code = """sequenceDiagram
    participant U as 用户
    participant F as 前端
    participant B as 后端
    participant D as 数据库
    
    U->>F: 点击生成图表
    F->>B: 发送Mermaid代码
    B->>B: 验证语法
    B->>D: 查询主题配置
    D-->>B: 返回配置
    B->>B: 生成图表
    B-->>F: 返回图表数据
    F-->>U: 显示图表"""
    
    result = generate_mermaid_diagram(
        mermaid=mermaid_code,
        theme="dark",
        backgroundColor="black",
        outputType="svg"
    )
    
    print("✅ 序列图生成成功")
    print(f"结果: {result[:200]}...")

def example_gantt_chart():
    """甘特图示例"""
    print("\n📅 甘特图示例")
    print("-" * 30)
    
    mermaid_code = """gantt
    title 项目开发计划
    dateFormat  YYYY-MM-DD
    section 需求分析
    需求调研    :done, req1, 2024-01-01, 2024-01-05
    需求文档    :done, req2, 2024-01-06, 2024-01-10
    section 设计阶段
    系统设计    :active, des1, 2024-01-11, 2024-01-20
    数据库设计  :des2, 2024-01-15, 2024-01-25
    section 开发阶段
    前端开发    :dev1, 2024-01-21, 2024-02-10
    后端开发    :dev2, 2024-01-26, 2024-02-15
    section 测试阶段
    单元测试    :test1, 2024-02-11, 2024-02-20
    集成测试    :test2, 2024-02-16, 2024-02-25
    section 部署
    部署上线    :deploy, 2024-02-26, 2024-03-01"""
    
    result = generate_mermaid_diagram(
        mermaid=mermaid_code,
        theme="neutral",
        backgroundColor="white",
        outputType="png"
    )
    
    print("✅ 甘特图生成成功")
    print(f"结果: {result[:200]}...")

def example_pie_chart():
    """饼图示例"""
    print("\n🥧 饼图示例")
    print("-" * 30)
    
    mermaid_code = """pie title 技术栈使用情况
    "JavaScript" : 35
    "Python" : 25
    "Java" : 20
    "C++" : 10
    "其他" : 10"""
    
    result = generate_mermaid_diagram(
        mermaid=mermaid_code,
        theme="default",
        backgroundColor="white",
        outputType="mermaid"
    )
    
    print("✅ 饼图生成成功")
    print(f"结果: {result[:200]}...")

def example_class_diagram():
    """类图示例"""
    print("\n🏗️ 类图示例")
    print("-" * 30)
    
    mermaid_code = """classDiagram
    class User {
        +String name
        +String email
        +String password
        +login()
        +logout()
        +updateProfile()
    }
    
    class Order {
        +String orderId
        +Date orderDate
        +double totalAmount
        +String status
        +createOrder()
        +cancelOrder()
        +updateStatus()
    }
    
    class Product {
        +String productId
        +String name
        +double price
        +int stock
        +getProductInfo()
        +updateStock()
    }
    
    User ||--o{ Order : places
    Order ||--o{ Product : contains"""
    
    result = generate_mermaid_diagram(
        mermaid=mermaid_code,
        theme="forest",
        backgroundColor="white",
        outputType="svg"
    )
    
    print("✅ 类图生成成功")
    print(f"结果: {result[:200]}...")

def example_state_diagram():
    """状态图示例"""
    print("\n🔄 状态图示例")
    print("-" * 30)
    
    mermaid_code = """stateDiagram-v2
    [*] --> 待处理
    待处理 --> 处理中 : 开始处理
    处理中 --> 已完成 : 处理完成
    处理中 --> 已拒绝 : 拒绝
    已完成 --> [*]
    已拒绝 --> [*]
    
    note right of 待处理
        新订单状态
    end note
    
    note right of 处理中
        正在处理订单
    end note
    
    note right of 已完成
        订单处理完成
    end note
    
    note right of 已拒绝
        订单被拒绝
    end note"""
    
    result = generate_mermaid_diagram(
        mermaid=mermaid_code,
        theme="dark",
        backgroundColor="black",
        outputType="png"
    )
    
    print("✅ 状态图生成成功")
    print(f"结果: {result[:200]}...")

def main():
    """主函数"""
    print("🚀 Excel MCP Server Mermaid集成使用示例")
    print("=" * 60)
    
    # 运行各种图表示例
    example_flowchart()
    example_sequence_diagram()
    example_gantt_chart()
    example_pie_chart()
    example_class_diagram()
    example_state_diagram()
    
    print("\n✅ 所有示例运行完成")

if __name__ == "__main__":
    main() 