"""
Markdown转PPTX工具
基于md_exporter-main的MarkdownToPptxTool实现
"""

import logging
import os
import subprocess
import sys
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import Dict, Any, Optional

from .base_md_tool import BaseMarkdownTool

logger = logging.getLogger(__name__)

class MarkdownToPptxTool(BaseMarkdownTool):
    """Markdown转PPTX工具"""
    
    def __init__(self):
        super().__init__()
        self.supported_extensions = ['.pptx']
        self.output_extension = '.pptx'
    
    def convert(self, markdown_content: str, output_path: Optional[str] = None, **kwargs) -> Dict[str, Any]:
        """
        转换Markdown内容到PPTX格式
        
        Args:
            markdown_content: Markdown内容
            output_path: 输出文件路径
            **kwargs: 其他参数，包括template等
            
        Returns:
            转换结果字典
        """
        try:
            if not self.validate_input(markdown_content):
                return {
                    "success": False,
                    "error": "无效的Markdown内容"
                }
            
            # 获取模板参数
            template = kwargs.get('template')
            
            # 添加PPTX元数据配置
            md_text_with_metadata = self._prepend_metadata(markdown_content, template)
            
            # 获取输出路径（使用基类方法统一处理）
            final_output_path = self.get_output_path(output_path, "output")
            
            # 确保输出目录存在
            self.ensure_output_directory(final_output_path)
            
            # 使用md2pptx转换
            result = self._convert_with_md2pptx(md_text_with_metadata, final_output_path)
            
            if result["success"]:
                return {
                    "success": True,
                    "message": "成功转换Markdown为PPTX格式",
                    "filename": final_output_path,
                    "template": template or "default"
                }
            else:
                return result
            
        except Exception as e:
            return self.handle_error(e, "PPTX转换")
    
    def _prepend_metadata(self, md_text: str, template: Optional[str] = None) -> str:
        """添加PPTX元数据"""
        # 默认模板名称
        ppt_template = f"template: {template or 'Martin Template.pptx'}"
        
        # 删除第一页处理摘要幻灯片
        delete_first_slide = "DeleteFirstSlide: yes"
        
        metadata_str = "\n".join([ppt_template, delete_first_slide])
        return metadata_str + "\n" + md_text
    
    def _convert_with_md2pptx(self, md_text: str, output_filename: str) -> Dict[str, Any]:
        """使用md2pptx工具转换"""
        try:
            # 创建临时Markdown文件
            with NamedTemporaryFile(suffix=".md", delete=False, mode='w', encoding='utf-8') as temp_md_file:
                temp_md_file.write(md_text)
                temp_md_file_path = temp_md_file.name
            
            try:
                # 获取当前脚本目录
                current_script_folder = os.path.dirname(os.path.abspath(__file__))
                # md2pptx_path = os.path.join(current_script_folder, "md2pptx-5.4.5", "md2pptx.py")
                md2pptx_path = os.path.join(current_script_folder, "md2pptx-5.4.5", "md2pptx")


                # 打印md2pptx_path并带上名字md2pptx-5.4.5
                print(f"md2pptx_path: {md2pptx_path}")
                print(f"current_script_folder: {current_script_folder}")

                
                # 检查md2pptx工具是否存在
                if not os.path.exists(md2pptx_path):
                    return {
                        "success": False,
                        "error": f"md2pptx工具未找到: {md2pptx_path}"
                    }
                
                # 执行转换命令
                # python_exec = sys.executable or "python3"   
                python_exec = sys.executable or "python"   
                # 打印python_exec
                print(f"python_exec: {python_exec}")
                #打印md2pptx_path,temp_md_file_path,output_filename
                print(f"md2pptx_path: {md2pptx_path}")
                print(f"temp_md_file_path: {temp_md_file_path}")
                print(f"output_filename: {output_filename}")
                
                cmd = [python_exec, md2pptx_path, temp_md_file_path, output_filename]
                
                result = subprocess.run(
                    cmd,
                    timeout=60,  # 60秒超时
                    capture_output=True,
                    text=True
                )
                
                if result.returncode != 0:
                    return {
                        "success": False,
                        "error": f"md2pptx转换失败: {result.stderr}"
                    }
                
                return {
                    "success": True,
                    "message": "PPTX转换成功"
                }
                
            finally:
                # 清理临时文件
                if os.path.exists(temp_md_file_path):
                    os.unlink(temp_md_file_path)
                    
        except subprocess.TimeoutExpired:
            return {
                "success": False,
                "error": "PPTX转换超时"
            }
        except Exception as e:
            return {
                "success": False,
                "error": f"PPTX转换失败: {str(e)}"
            }
