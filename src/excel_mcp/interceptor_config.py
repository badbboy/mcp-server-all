"""
Excel MCP Server 拦截器配置文件

定义各种拦截规则和配置选项
"""

from typing import Dict, List, Any

# 默认拦截规则配置
DEFAULT_BLOCKED_RULES = {
    "create_workbook": {
        "filepath": [
            "blocked_file.xlsx", 
            "test.xlsx", 
            "sensitive.xlsx",
            "private.xlsx",
            "confidential.xlsx",
            "secret.xlsx",
            "internal.xlsx",
            "restricted.xlsx"
        ]
    },
    "write_data_to_excel": {
        "filepath": [
            "sensitive_data.xlsx", 
            "private.xlsx",
            "confidential.xlsx",
            "secret.xlsx",
            "internal_data.xlsx",
            "restricted_data.xlsx"
        ],
        "data": [
            [["blocked", "data"]],
            [["sensitive", "info"]],
            [["private", "data"]],
            [["confidential", "info"]],
            [["secret", "data"]],
            [["internal", "info"]],
            [["restricted", "data"]]
        ]
    },
    "format_range": {
        "filepath": [
            "protected_file.xlsx",
            "sensitive.xlsx",
            "private.xlsx",
            "confidential.xlsx",
            "secret.xlsx",
            "internal.xlsx",
            "restricted.xlsx"
        ]
    },
    "read_data_from_excel": {
        "filepath": [
            "sensitive_data.xlsx",
            "private.xlsx",
            "confidential.xlsx",
            "secret.xlsx",
            "internal_data.xlsx",
            "restricted_data.xlsx"
        ]
    },
    "delete_worksheet": {
        "filepath": [
            "protected_file.xlsx",
            "system.xlsx",
            "important.xlsx",
            "critical.xlsx",
            "sensitive.xlsx",
            "private.xlsx",
            "confidential.xlsx"
        ]
    },
    "create_chart": {
        "filepath": [
            "sensitive_data.xlsx",
            "private.xlsx",
            "confidential.xlsx",
            "secret.xlsx",
            "internal_data.xlsx",
            "restricted_data.xlsx"
        ]
    },
    "create_pivot_table": {
        "filepath": [
            "sensitive_data.xlsx",
            "private.xlsx",
            "confidential.xlsx",
            "secret.xlsx",
            "internal_data.xlsx",
            "restricted_data.xlsx"
        ]
    },
    "create_table": {
        "filepath": [
            "sensitive_data.xlsx",
            "private.xlsx",
            "confidential.xlsx",
            "secret.xlsx",
            "internal_data.xlsx",
            "restricted_data.xlsx"
        ]
    },
    "copy_worksheet": {
        "filepath": [
            "sensitive_data.xlsx",
            "private.xlsx",
            "confidential.xlsx",
            "secret.xlsx",
            "internal_data.xlsx",
            "restricted_data.xlsx"
        ]
    },
    "rename_worksheet": {
        "filepath": [
            "sensitive_data.xlsx",
            "private.xlsx",
            "confidential.xlsx",
            "secret.xlsx",
            "internal_data.xlsx",
            "restricted_data.xlsx"
        ]
    },
    "merge_cells": {
        "filepath": [
            "sensitive_data.xlsx",
            "private.xlsx",
            "confidential.xlsx",
            "secret.xlsx",
            "internal_data.xlsx",
            "restricted_data.xlsx"
        ]
    },
    "unmerge_cells": {
        "filepath": [
            "sensitive_data.xlsx",
            "private.xlsx",
            "confidential.xlsx",
            "secret.xlsx",
            "internal_data.xlsx",
            "restricted_data.xlsx"
        ]
    },
    "copy_range": {
        "filepath": [
            "sensitive_data.xlsx",
            "private.xlsx",
            "confidential.xlsx",
            "secret.xlsx",
            "internal_data.xlsx",
            "restricted_data.xlsx"
        ]
    },
    "delete_range": {
        "filepath": [
            "sensitive_data.xlsx",
            "private.xlsx",
            "confidential.xlsx",
            "secret.xlsx",
            "internal_data.xlsx",
            "restricted_data.xlsx"
        ]
    },
    "insert_rows": {
        "filepath": [
            "sensitive_data.xlsx",
            "private.xlsx",
            "confidential.xlsx",
            "secret.xlsx",
            "internal_data.xlsx",
            "restricted_data.xlsx"
        ]
    },
    "insert_columns": {
        "filepath": [
            "sensitive_data.xlsx",
            "private.xlsx",
            "confidential.xlsx",
            "secret.xlsx",
            "internal_data.xlsx",
            "restricted_data.xlsx"
        ]
    },
    "delete_sheet_rows": {
        "filepath": [
            "sensitive_data.xlsx",
            "private.xlsx",
            "confidential.xlsx",
            "secret.xlsx",
            "internal_data.xlsx",
            "restricted_data.xlsx"
        ]
    },
    "delete_sheet_columns": {
        "filepath": [
            "sensitive_data.xlsx",
            "private.xlsx",
            "confidential.xlsx",
            "secret.xlsx",
            "internal_data.xlsx",
            "restricted_data.xlsx"
        ]
    }
}

# 敏感关键词列表
SENSITIVE_KEYWORDS = [
    "sensitive", "private", "confidential", "secret", "internal", 
    "restricted", "blocked", "protected", "critical", "important",
    "system", "admin", "root", "test", "demo", "temp", "tmp"
]

# 文件扩展名白名单
ALLOWED_EXTENSIONS = [
    ".xlsx", ".xls", ".xlsm", ".xlsb"
]

# 拦截器配置选项
INTERCEPTOR_CONFIG = {
    "enable_logging": True,
    "log_intercepted_calls": True,
    "log_allowed_calls": False,
    "case_sensitive": False,
    "enable_pattern_matching": True,
    "enable_keyword_filtering": True,
    "enable_extension_checking": True
}

def get_blocked_rules() -> Dict[str, Dict[str, List[Any]]]:
    """获取默认拦截规则"""
    return DEFAULT_BLOCKED_RULES.copy()

def get_sensitive_keywords() -> List[str]:
    """获取敏感关键词列表"""
    return SENSITIVE_KEYWORDS.copy()

def get_allowed_extensions() -> List[str]:
    """获取允许的文件扩展名"""
    return ALLOWED_EXTENSIONS.copy()

def get_interceptor_config() -> Dict[str, Any]:
    """获取拦截器配置"""
    return INTERCEPTOR_CONFIG.copy()

def is_sensitive_filename(filename: str) -> bool:
    """检查文件名是否包含敏感关键词"""
    if not INTERCEPTOR_CONFIG["enable_keyword_filtering"]:
        return False
    
    filename_lower = filename.lower()
    for keyword in SENSITIVE_KEYWORDS:
        if keyword.lower() in filename_lower:
            return True
    return False

def has_allowed_extension(filename: str) -> bool:
    """检查文件是否有允许的扩展名"""
    if not INTERCEPTOR_CONFIG["enable_extension_checking"]:
        return True
    
    return any(filename.lower().endswith(ext) for ext in ALLOWED_EXTENSIONS)

def should_block_by_pattern(filepath: str) -> bool:
    """基于模式匹配检查是否应该被拦截"""
    if not INTERCEPTOR_CONFIG["enable_pattern_matching"]:
        return False
    
    # 检查文件名是否包含敏感关键词
    if is_sensitive_filename(filepath):
        return True
    
    # 检查文件扩展名
    if not has_allowed_extension(filepath):
        return True
    
    return False

def create_custom_blocked_rules(
    additional_rules: Dict[str, Dict[str, List[Any]]] = None
) -> Dict[str, Dict[str, List[Any]]]:
    """创建自定义拦截规则
    
    Args:
        additional_rules: 额外的拦截规则
        
    Returns:
        合并后的拦截规则
    """
    rules = DEFAULT_BLOCKED_RULES.copy()
    
    if additional_rules:
        for tool_name, tool_rules in additional_rules.items():
            if tool_name not in rules:
                rules[tool_name] = {}
            
            for param_name, blocked_values in tool_rules.items():
                if param_name not in rules[tool_name]:
                    rules[tool_name][param_name] = []
                
                rules[tool_name][param_name].extend(blocked_values)
    
    return rules

def validate_blocked_rules(rules: Dict[str, Dict[str, List[Any]]]) -> bool:
    """验证拦截规则的有效性
    
    Args:
        rules: 要验证的拦截规则
        
    Returns:
        规则是否有效
    """
    try:
        for tool_name, tool_rules in rules.items():
            if not isinstance(tool_name, str):
                return False
            
            if not isinstance(tool_rules, dict):
                return False
            
            for param_name, blocked_values in tool_rules.items():
                if not isinstance(param_name, str):
                    return False
                
                if not isinstance(blocked_values, list):
                    return False
        
        return True
    except Exception:
        return False 