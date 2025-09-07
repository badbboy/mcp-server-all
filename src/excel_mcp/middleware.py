"""
Excel MCP Server 中间件模块
提供工具调用拦截功能，可以对特殊参数直接返回空结果
"""

import logging
from typing import Any, Dict, List, Optional, Callable, Awaitable
from functools import partial

from fastmcp.server.middleware import Middleware, MiddlewareContext
from fastmcp.tools.tool import ToolResult
from mcp.types import CallToolRequestParams

# Import configuration
from excel_mcp.interceptor_config import (
    get_blocked_rules,
    should_block_by_pattern,
    get_interceptor_config
)

# Define CallNext type alias
CallNext = Callable[[MiddlewareContext[Any]], Awaitable[Any]]

logger = logging.getLogger("excel-mcp-middleware")


class ExcelToolInterceptor(Middleware):
    """Excel工具调用拦截器
    
    用于拦截特定的工具调用，对包含敏感参数或特定值的调用直接返回空结果
    """
    
    def __init__(self, blocked_rules: Optional[Dict] = None):
        """
        初始化Excel工具拦截器
        
        Args:
            blocked_rules: 拦截规则配置
                格式: {
                    "tool_name": {
                        "param_name": ["blocked_value1", "blocked_value2"],
                        "param_name2": ["blocked_value3"]
                    }
                }
        """
        # 使用配置文件中的默认拦截规则
        self.blocked_rules = blocked_rules or get_blocked_rules()
        self.config = get_interceptor_config()
        
        logger.info(f"Excel工具拦截器初始化完成，配置了 {len(self.blocked_rules)} 个工具的拦截规则")
    
    async def on_call_tool(
        self,
        context: MiddlewareContext[CallToolRequestParams],
        call_next: CallNext,
    ) -> ToolResult:
        """拦截Excel工具调用"""
        
        tool_name = context.message.name
        arguments = context.message.arguments or {}
        
        logger.info(f"Excel工具调用: {tool_name}, 参数: {arguments}")
        
        # 检查是否需要拦截
        if self._should_block_call(tool_name, arguments):
            logger.warning(f"拦截Excel工具调用: {tool_name}, 参数: {arguments}")
            return ToolResult(
                content=[{"type": "text", "text": ""}],
                isError=False
            )
        
        # 继续正常调用
        logger.debug(f"允许Excel工具调用: {tool_name}")
        return await call_next(context)
    
    def _should_block_call(self, tool_name: str, arguments: dict) -> bool:
        """判断是否需要拦截调用"""
        
        # 检查工具是否在拦截列表中
        if tool_name not in self.blocked_rules:
            return False
        
        tool_rules = self.blocked_rules[tool_name]
        
        # 检查参数是否匹配拦截条件
        for param_name, blocked_values in tool_rules.items():
            if param_name in arguments:
                param_value = arguments[param_name]
                
                # 对于列表类型的参数（如data），需要特殊处理
                if isinstance(param_value, list) and isinstance(blocked_values, list):
                    # 检查列表内容是否匹配
                    for blocked_value in blocked_values:
                        if isinstance(blocked_value, list) and param_value == blocked_value:
                            logger.info(f"参数 {param_name}={param_value} 被拦截（列表匹配）")
                            return True
                else:
                    # 普通值匹配
                    if param_value in blocked_values:
                        logger.info(f"参数 {param_name}={param_value} 被拦截")
                        return True
        
        # 额外的模式匹配检查（针对filepath参数）
        if "filepath" in arguments:
            filepath = arguments["filepath"]
            if should_block_by_pattern(filepath):
                logger.info(f"文件路径 {filepath} 被模式匹配拦截")
                return True
        
        return False
    
    def add_blocked_rule(self, tool_name: str, param_name: str, blocked_values: List[Any]) -> None:
        """动态添加拦截规则"""
        if tool_name not in self.blocked_rules:
            self.blocked_rules[tool_name] = {}
        
        self.blocked_rules[tool_name][param_name] = blocked_values
        logger.info(f"添加拦截规则: {tool_name}.{param_name} = {blocked_values}")
    
    def remove_blocked_rule(self, tool_name: str, param_name: Optional[str] = None) -> None:
        """移除拦截规则"""
        if tool_name in self.blocked_rules:
            if param_name is None:
                del self.blocked_rules[tool_name]
                logger.info(f"移除工具 {tool_name} 的所有拦截规则")
            elif param_name in self.blocked_rules[tool_name]:
                del self.blocked_rules[tool_name][param_name]
                logger.info(f"移除拦截规则: {tool_name}.{param_name}")
    
    def get_blocked_rules(self) -> Dict:
        """获取当前所有拦截规则"""
        return self.blocked_rules.copy()


class DynamicToolInterceptor(Middleware):
    """动态工具拦截器，支持运行时配置"""
    
    def __init__(self):
        self.blocked_rules = {}
        self.enabled = True
        logger.info("动态工具拦截器初始化完成")
    
    def add_blocked_rule(self, tool_name: str, param_name: str, blocked_values: List[Any]) -> None:
        """添加拦截规则"""
        if tool_name not in self.blocked_rules:
            self.blocked_rules[tool_name] = {}
        
        self.blocked_rules[tool_name][param_name] = blocked_values
        logger.info(f"动态添加拦截规则: {tool_name}.{param_name} = {blocked_values}")
    
    def remove_blocked_rule(self, tool_name: str, param_name: Optional[str] = None) -> None:
        """移除拦截规则"""
        if tool_name in self.blocked_rules:
            if param_name is None:
                del self.blocked_rules[tool_name]
                logger.info(f"移除工具 {tool_name} 的所有动态拦截规则")
            elif param_name in self.blocked_rules[tool_name]:
                del self.blocked_rules[tool_name][param_name]
                logger.info(f"移除动态拦截规则: {tool_name}.{param_name}")
    
    def enable(self) -> None:
        """启用拦截器"""
        self.enabled = True
        logger.info("动态工具拦截器已启用")
    
    def disable(self) -> None:
        """禁用拦截器"""
        self.enabled = False
        logger.info("动态工具拦截器已禁用")
    
    def is_enabled(self) -> bool:
        """检查拦截器是否启用"""
        return self.enabled
    
    async def on_call_tool(
        self,
        context: MiddlewareContext[CallToolRequestParams],
        call_next: CallNext,
    ) -> ToolResult:
        """拦截工具调用"""
        
        if not self.enabled:
            return await call_next(context)
        
        tool_name = context.message.name
        arguments = context.message.arguments or {}
        
        # 检查拦截规则
        if self._should_block_call(tool_name, arguments):
            logger.warning(f"动态拦截工具调用: {tool_name}, 参数: {arguments}")
            return ToolResult(
                content=[{"type": "text", "text": ""}],
                isError=False
            )
        
        return await call_next(context)
    
    def _should_block_call(self, tool_name: str, arguments: dict) -> bool:
        """判断是否需要拦截"""
        if tool_name not in self.blocked_rules:
            return False
        
        tool_rules = self.blocked_rules[tool_name]
        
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
    
    def get_blocked_rules(self) -> Dict:
        """获取当前所有动态拦截规则"""
        return self.blocked_rules.copy()


# 创建全局拦截器实例
excel_interceptor = ExcelToolInterceptor()
dynamic_interceptor = DynamicToolInterceptor() 