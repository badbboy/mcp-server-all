"""
基础Markdown转换工具类
提供通用的转换接口和错误处理
"""

import logging
import os
from abc import ABC, abstractmethod
from typing import Any, Dict, Optional
from pathlib import Path

logger = logging.getLogger(__name__)

class BaseMarkdownTool(ABC):
    """Markdown转换工具基类"""
    
    def __init__(self):
        self.name = self.__class__.__name__
        self.logger = logging.getLogger(f"md_tool.{self.name}")
        # 设置默认输出目录为md_files
        self.default_output_dir = self._get_default_output_dir()
    
    @abstractmethod
    def convert(self, markdown_content: str, output_path: Optional[str] = None, **kwargs) -> Dict[str, Any]:
        """
        转换Markdown内容到目标格式
        
        Args:
            markdown_content: Markdown内容字符串
            output_path: 输出文件路径（可选）
            **kwargs: 其他转换参数
            
        Returns:
            包含转换结果的字典
        """
        pass
    
    def validate_input(self, markdown_content: str) -> bool:
        """验证输入的Markdown内容"""
        if not markdown_content or not isinstance(markdown_content, str):
            return False
        if len(markdown_content.strip()) == 0:
            return False
        return True
    
    def _get_default_output_dir(self) -> str:
        """获取默认输出目录路径"""
        # 获取项目根目录
        current_dir = os.path.dirname(os.path.abspath(__file__))
        # 向上查找项目根目录（包含pyproject.toml的目录）
        while current_dir != os.path.dirname(current_dir):
            if os.path.exists(os.path.join(current_dir, 'pyproject.toml')):
                break
            current_dir = os.path.dirname(current_dir)
        
        # 创建md_files目录
        md_files_dir = os.path.join(current_dir, 'md_files')
        os.makedirs(md_files_dir, exist_ok=True)
        return md_files_dir
    
    def get_output_path(self, output_path: Optional[str] = None, default_filename: str = "output") -> str:
        """获取输出文件路径，如果未指定则使用默认目录"""
        if output_path:
            # 如果指定了完整路径，使用指定路径
            if os.path.isabs(output_path) or os.path.dirname(output_path):
                return output_path
            # 如果只是文件名，放到md_files目录
            else:
                return os.path.join(self.default_output_dir, output_path)
        else:
            # 使用默认文件名和扩展名
            return os.path.join(self.default_output_dir, f"{default_filename}{self.output_extension}")
    
    def ensure_output_directory(self, output_path: str) -> None:
        """确保输出目录存在"""
        if output_path:
            output_dir = Path(output_path).parent
            output_dir.mkdir(parents=True, exist_ok=True)
    
    def handle_error(self, error: Exception, operation: str) -> Dict[str, Any]:
        """统一错误处理"""
        error_msg = f"转换失败 ({operation}): {str(error)}"
        self.logger.error(error_msg)
        return {
            "success": False,
            "error": error_msg,
            "operation": operation
        }
    
    def log_operation(self, operation: str, **kwargs):
        """记录操作日志"""
        self.logger.info(f"执行操作: {operation}, 参数: {kwargs}")
