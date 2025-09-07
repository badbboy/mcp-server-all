"""
增强版Markdown转PDF工具
使用reportlab库，更好的中文字体支持
"""

import logging
from typing import Any, Dict, Optional
from pathlib import Path
import re

from .base_md_tool import BaseMarkdownTool

logger = logging.getLogger(__name__)

class MarkdownToPdfEnhancedTool(BaseMarkdownTool):
    """增强版Markdown转PDF工具"""
    
    def __init__(self):
        super().__init__()
        self.supported_extensions = [".pdf"]
        self.output_extension = ".pdf"
    
    def convert(self, markdown_content: str, output_path: Optional[str] = None, **kwargs) -> Dict[str, Any]:
        """
        转换Markdown内容到PDF
        
        Args:
            markdown_content: Markdown内容
            output_path: 输出文件路径
            **kwargs: 其他参数
            
        Returns:
            转换结果字典
        """
        try:
            self.log_operation("convert_to_pdf_enhanced", output_path=output_path)
            
            # 验证输入
            if not self.validate_input(markdown_content):
                return self.handle_error(ValueError("无效的Markdown内容"), "validate_input")
            
            # 确保输出目录存在
            if output_path:
                self.ensure_output_directory(output_path)
            
            # 生成输出路径
            if not output_path:
                output_path = "output.md.pdf"
            
            if not output_path.endswith('.pdf'):
                output_path += '.pdf'
            
            # 使用reportlab转换
            result = self._convert_with_reportlab(markdown_content, output_path)
            
            if result["success"]:
                return {
                    "success": True,
                    "output_path": output_path,
                    "file_size": result.get("file_size", 0),
                    "message": f"成功转换Markdown到PDF: {output_path}"
                }
            else:
                return result
            
        except Exception as e:
            return self.handle_error(e, "convert_to_pdf_enhanced")
    
    def _convert_with_reportlab(self, markdown_content: str, output_path: str) -> Dict[str, Any]:
        """使用reportlab转换PDF"""
        try:
            from reportlab.lib.pagesizes import A4
            from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.lib.units import inch
            from reportlab.lib import colors
            from reportlab.pdfbase import pdfmetrics
            from reportlab.pdfbase.ttfonts import TTFont
            from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT
            
            # 注册中文字体
            try:
                # 尝试注册系统中文字体
                pdfmetrics.registerFont(TTFont('SimSun', 'C:/Windows/Fonts/simsun.ttc'))
                pdfmetrics.registerFont(TTFont('MicrosoftYaHei', 'C:/Windows/Fonts/msyh.ttc'))
                chinese_font = 'SimSun'
            except:
                try:
                    # 尝试注册其他中文字体
                    pdfmetrics.registerFont(TTFont('SimHei', 'C:/Windows/Fonts/simhei.ttf'))
                    chinese_font = 'SimHei'
                except:
                    # 使用默认字体
                    chinese_font = 'Helvetica'
            
            # 创建PDF文档
            doc = SimpleDocTemplate(output_path, pagesize=A4)
            story = []
            
            # 获取样式
            styles = getSampleStyleSheet()
            
            # 创建中文字体样式
            chinese_style = ParagraphStyle(
                'ChineseStyle',
                parent=styles['Normal'],
                fontName=chinese_font,
                fontSize=12,
                leading=18,
                alignment=TA_LEFT
            )
            
            title_style = ParagraphStyle(
                'ChineseTitle',
                parent=styles['Heading1'],
                fontName=chinese_font,
                fontSize=18,
                leading=24,
                alignment=TA_LEFT
            )
            
            # 解析Markdown内容
            lines = markdown_content.split('\n')
            in_code_block = False
            code_content = []
            
            for line in lines:
                line = line.strip()
                
                if line.startswith('```'):
                    if in_code_block:
                        # 结束代码块
                        if code_content:
                            code_text = '\n'.join(code_content)
                            story.append(Paragraph(f'<font name="Courier">{code_text}</font>', chinese_style))
                            code_content = []
                        in_code_block = False
                    else:
                        # 开始代码块
                        in_code_block = True
                    continue
                
                if in_code_block:
                    code_content.append(line)
                    continue
                
                # 处理标题
                if line.startswith('#'):
                    level = len(line) - len(line.lstrip('#'))
                    title_text = line.lstrip('# ').strip()
                    if level == 1:
                        story.append(Paragraph(title_text, title_style))
                    else:
                        story.append(Paragraph(title_text, chinese_style))
                    story.append(Spacer(1, 12))
                    continue
                
                # 处理表格
                if '|' in line and not line.startswith('|'):
                    # 这是一个表格行
                    table_data = []
                    table_lines = []
                    i = lines.index(line)
                    
                    # 收集表格行
                    while i < len(lines) and '|' in lines[i]:
                        if lines[i].strip():
                            table_lines.append(lines[i])
                        i += 1
                    
                    # 解析表格
                    if table_lines:
                        for table_line in table_lines:
                            cells = [cell.strip() for cell in table_line.split('|')[1:-1]]
                            if cells:
                                table_data.append(cells)
                        
                        if table_data:
                            # 创建表格
                            table = Table(table_data)
                            table.setStyle(TableStyle([
                                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                                ('FONTNAME', (0, 0), (-1, -1), chinese_font),
                                ('FONTSIZE', (0, 0), (-1, -1), 10),
                                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                                ('GRID', (0, 0), (-1, -1), 1, colors.black)
                            ]))
                            story.append(table)
                            story.append(Spacer(1, 12))
                    continue
                
                # 处理普通段落
                if line:
                    # 处理粗体和斜体
                    line = re.sub(r'\*\*(.*?)\*\*', r'<b>\1</b>', line)
                    line = re.sub(r'\*(.*?)\*', r'<i>\1</i>', line)
                    
                    story.append(Paragraph(line, chinese_style))
                    story.append(Spacer(1, 6))
            
            # 构建PDF
            doc.build(story)
            
            # 获取文件大小
            file_size = Path(output_path).stat().st_size
            
            return {
                "success": True,
                "file_size": file_size
            }
            
        except ImportError:
            return {
                "success": False,
                "error": "reportlab库未安装，请运行: pip install reportlab"
            }
        except Exception as e:
            return {
                "success": False,
                "error": f"PDF转换失败: {str(e)}"
            }
