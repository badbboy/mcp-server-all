# Excel MCP Server 工具调用拦截器

## 概述

Excel MCP Server 现在支持工具调用拦截功能，可以对特定的工具调用进行拦截，并对包含敏感参数或特定值的调用直接返回空结果。这个功能提供了多层安全保护，确保敏感文件和数据不被意外操作。

## 功能特性

### 🔒 安全保护
- **文件路径拦截**: 阻止对敏感文件的访问和操作
- **数据内容拦截**: 阻止写入敏感数据内容
- **模式匹配**: 基于文件名模式进行智能拦截
- **关键词过滤**: 自动检测包含敏感关键词的文件名

### ⚙️ 灵活配置
- **可配置规则**: 支持自定义拦截规则
- **动态控制**: 运行时启用/禁用拦截器
- **多级拦截**: 支持精确匹配和模式匹配
- **日志记录**: 详细的拦截日志记录

### 🛠️ 易于使用
- **即插即用**: 无需修改现有工具函数
- **向后兼容**: 不影响正常的工具调用
- **透明操作**: 客户端无感知的拦截机制

## 快速开始

### 1. 基本使用

拦截器已经集成到Excel MCP Server中，启动服务器时会自动启用：

```bash
uvx excel-mcp-server stdio
```

### 2. 查看拦截规则

```python
from excel_mcp.middleware import excel_interceptor

# 获取当前拦截规则
rules = excel_interceptor.get_blocked_rules()
print(rules)
```

### 3. 动态添加拦截规则

```python
from excel_mcp.middleware import dynamic_interceptor

# 添加新的拦截规则
dynamic_interceptor.add_blocked_rule(
    "create_workbook", 
    "filepath", 
    ["new_blocked_file.xlsx"]
)

# 移除拦截规则
dynamic_interceptor.remove_blocked_rule("create_workbook", "filepath")

# 启用/禁用拦截器
dynamic_interceptor.disable()  # 禁用
dynamic_interceptor.enable()   # 启用
```

## 拦截规则配置

### 默认拦截规则

系统预定义了以下拦截规则：

#### 文件路径拦截
- `blocked_file.xlsx`
- `sensitive.xlsx`
- `private.xlsx`
- `confidential.xlsx`
- `secret.xlsx`
- `internal.xlsx`
- `restricted.xlsx`

#### 数据内容拦截
- `[["blocked", "data"]]`
- `[["sensitive", "info"]]`
- `[["private", "data"]]`
- `[["confidential", "info"]]`

#### 支持的工具
- `create_workbook`
- `write_data_to_excel`
- `read_data_from_excel`
- `format_range`
- `delete_worksheet`
- `create_chart`
- `create_pivot_table`
- `create_table`
- `copy_worksheet`
- `rename_worksheet`
- `merge_cells`
- `unmerge_cells`
- `copy_range`
- `delete_range`
- `insert_rows`
- `insert_columns`
- `delete_sheet_rows`
- `delete_sheet_columns`

### 自定义拦截规则

```python
from excel_mcp.middleware import ExcelToolInterceptor
from excel_mcp.interceptor_config import create_custom_blocked_rules

# 创建自定义规则
custom_rules = {
    "create_workbook": {
        "filepath": ["my_blocked_file.xlsx", "test_file.xlsx"]
    },
    "write_data_to_excel": {
        "data": [[["my_sensitive", "data"]]]
    }
}

# 创建自定义拦截器
custom_interceptor = ExcelToolInterceptor(custom_rules)
```

## 模式匹配功能

### 敏感关键词检测

系统会自动检测文件名中的敏感关键词：

- `sensitive`
- `private`
- `confidential`
- `secret`
- `internal`
- `restricted`
- `blocked`
- `protected`
- `critical`
- `important`
- `system`
- `admin`
- `root`
- `test`
- `demo`
- `temp`
- `tmp`

### 文件扩展名检查

只允许以下Excel文件扩展名：

- `.xlsx`
- `.xls`
- `.xlsm`
- `.xlsb`

## 配置选项

### 拦截器配置

```python
from excel_mcp.interceptor_config import get_interceptor_config

config = get_interceptor_config()
# {
#     "enable_logging": True,
#     "log_intercepted_calls": True,
#     "log_allowed_calls": False,
#     "case_sensitive": False,
#     "enable_pattern_matching": True,
#     "enable_keyword_filtering": True,
#     "enable_extension_checking": True
# }
```

### 配置说明

- `enable_logging`: 是否启用日志记录
- `log_intercepted_calls`: 是否记录被拦截的调用
- `log_allowed_calls`: 是否记录允许的调用
- `case_sensitive`: 是否区分大小写
- `enable_pattern_matching`: 是否启用模式匹配
- `enable_keyword_filtering`: 是否启用关键词过滤
- `enable_extension_checking`: 是否启用扩展名检查

## 使用示例

### 示例1: 基本拦截

```python
# 这个调用会被拦截
result = await client.call_tool("create_workbook", {
    "filepath": "sensitive.xlsx"
})
# result = "" (空结果)

# 这个调用会被允许
result = await client.call_tool("create_workbook", {
    "filepath": "normal_file.xlsx"
})
# result = "Created workbook: normal_file.xlsx"
```

### 示例2: 数据内容拦截

```python
# 这个调用会被拦截
result = await client.call_tool("write_data_to_excel", {
    "filepath": "normal.xlsx",
    "sheet_name": "Sheet1",
    "data": [["blocked", "data"]]
})
# result = "" (空结果)

# 这个调用会被允许
result = await client.call_tool("write_data_to_excel", {
    "filepath": "normal.xlsx",
    "sheet_name": "Sheet1",
    "data": [["normal", "data"]]
})
# result = "Data written successfully"
```

### 示例3: 动态规则管理

```python
from excel_mcp.middleware import dynamic_interceptor

# 添加临时拦截规则
dynamic_interceptor.add_blocked_rule(
    "create_workbook",
    "filepath",
    ["temporary_blocked.xlsx"]
)

# 执行一些操作...

# 移除临时规则
dynamic_interceptor.remove_blocked_rule("create_workbook", "filepath")
```

## 日志记录

拦截器会记录详细的日志信息：

```
2024-01-01 12:00:00 - excel-mcp-middleware - INFO - Excel工具调用: create_workbook, 参数: {'filepath': 'sensitive.xlsx'}
2024-01-01 12:00:00 - excel-mcp-middleware - WARNING - 拦截Excel工具调用: create_workbook, 参数: {'filepath': 'sensitive.xlsx'}
2024-01-01 12:00:00 - excel-mcp-middleware - INFO - 文件路径 sensitive.xlsx 被模式匹配拦截
```

## 最佳实践

### 1. 规则设计
- 使用明确的文件名模式
- 避免过于宽泛的规则
- 定期审查和更新规则

### 2. 性能考虑
- 拦截规则应该简洁高效
- 避免复杂的正则表达式
- 合理使用模式匹配功能

### 3. 安全策略
- 定期更新敏感关键词列表
- 监控拦截日志
- 建立应急响应机制

### 4. 维护管理
- 定期备份拦截规则配置
- 建立规则变更审批流程
- 保持配置文档的更新

## 故障排除

### 常见问题

1. **拦截器不工作**
   - 检查中间件是否正确添加
   - 验证日志配置
   - 确认规则格式正确

2. **误拦截正常调用**
   - 检查拦截规则是否过于宽泛
   - 调整模式匹配设置
   - 临时禁用拦截器进行测试

3. **性能问题**
   - 减少拦截规则数量
   - 优化模式匹配逻辑
   - 调整日志级别

### 调试技巧

```python
# 启用详细日志
import logging
logging.getLogger("excel-mcp-middleware").setLevel(logging.DEBUG)

# 临时禁用拦截器
dynamic_interceptor.disable()

# 查看当前规则
print(excel_interceptor.get_blocked_rules())
```

## 更新日志

### v0.1.6
- 初始版本发布
- 支持基本的工具调用拦截
- 提供配置化的拦截规则
- 集成模式匹配功能

## 贡献指南

欢迎提交问题和改进建议：

1. Fork 项目
2. 创建功能分支
3. 提交更改
4. 推送到分支
5. 创建 Pull Request

## 许可证

本项目采用 MIT 许可证 - 详见 [LICENSE](LICENSE) 文件。 