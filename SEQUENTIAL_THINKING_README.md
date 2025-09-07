# Sequential Thinking 功能集成

Excel MCP Server 现在集成了 Sequential Thinking 功能，允许用户进行结构化的思维过程管理。

## 功能概述

Sequential Thinking 模块提供了以下核心功能：

- **结构化思维框架**：通过标准的认知阶段组织思维（问题定义、研究、分析、综合、结论）
- **思维跟踪**：记录和管理带有元数据的顺序思维
- **相关思维分析**：识别相似思维之间的连接
- **进度监控**：跟踪在整个思维序列中的位置
- **摘要生成**：创建整个思维过程的简洁概述
- **持久化存储**：自动保存思维会话，支持线程安全
- **数据导入/导出**：共享和重用思维会话

## 可用工具

### 1. `process_thought`

记录和分析思维过程中的新思维。

**参数：**
- `thought` (string): 思维内容
- `thought_number` (integer): 在序列中的位置（例如，1表示第一个思维）
- `total_thoughts` (integer): 序列中预期的总思维数
- `next_thought_needed` (boolean): 在此思维之后是否需要更多思维
- `stage` (string): 思维阶段 - 必须是以下之一：
  - "Problem Definition"（问题定义）
  - "Research"（研究）
  - "Analysis"（分析）
  - "Synthesis"（综合）
  - "Conclusion"（结论）
- `tags` (list of strings, optional): 思维的关键词或类别
- `axioms_used` (list of strings, optional): 在思维中应用的原则或公理
- `assumptions_challenged` (list of strings, optional): 思维质疑或挑战的假设

**示例：**
```json
{
  "thought": "气候变化问题需要分析多个因素，包括排放、政策和技术采用。",
  "thought_number": 1,
  "total_thoughts": 5,
  "next_thought_needed": true,
  "stage": "Problem Definition",
  "tags": ["climate", "global policy", "systems thinking"],
  "axioms_used": ["复杂问题需要多方面解决方案"],
  "assumptions_challenged": ["技术本身可以解决气候变化"]
}
```

### 2. `generate_thinking_summary`

生成整个思维过程的摘要。

**示例输出：**
```json
{
  "summary": {
    "totalThoughts": 5,
    "stages": {
      "Problem Definition": 1,
      "Research": 1,
      "Analysis": 1,
      "Synthesis": 1,
      "Conclusion": 1
    },
    "timeline": [
      {"number": 1, "stage": "Problem Definition"},
      {"number": 2, "stage": "Research"},
      {"number": 3, "stage": "Analysis"},
      {"number": 4, "stage": "Synthesis"},
      {"number": 5, "stage": "Conclusion"}
    ]
  }
}
```

### 3. `clear_thinking_history`

重置思维过程，清除所有记录的思维。

### 4. `export_thinking_session`

将当前思维会话导出到文件。

**参数：**
- `file_path` (string): 保存导出会话的路径

### 5. `import_thinking_session`

从文件导入思维会话。

**参数：**
- `file_path` (string): 要导入的文件路径

## 实际应用

- **决策制定**：系统地处理重要决策
- **问题解决**：将复杂问题分解为可管理的组件
- **研究规划**：通过明确的阶段构建研究方法
- **写作组织**：在写作前逐步发展想法
- **项目分析**：通过定义的分析阶段评估项目

## 技术特性

- **类型安全**：全面的类型注释和验证
- **线程安全**：使用文件锁确保数据一致性
- **错误处理**：优雅处理边缘情况和损坏数据
- **可扩展架构**：易于自定义和扩展功能
- **持久化存储**：自动保存和备份功能

## 存储位置

默认情况下，思维数据存储在用户主目录的 `.mcp_sequential_thinking` 文件夹中。可以通过环境变量 `MCP_STORAGE_DIR` 自定义存储位置。

## 集成说明

Sequential Thinking 功能已完全集成到 Excel MCP Server 中，作为独立的模块维护。所有功能都通过标准的 MCP 工具接口提供，与现有的 Excel 操作和 Markdown 转换功能无缝协作。
