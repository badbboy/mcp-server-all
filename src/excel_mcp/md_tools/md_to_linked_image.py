"""
Markdown链接图片工具
基于md_exporter-main的MarkdownToLinkedImageTool实现
"""

import logging
import re
from typing import Dict, Any, Optional, List

from .base_md_tool import BaseMarkdownTool

logger = logging.getLogger(__name__)

class MarkdownToLinkedImageTool(BaseMarkdownTool):
    """Markdown链接图片工具"""
    
    def __init__(self):
        super().__init__()
        self.supported_extensions = ['.md']
        self.output_extension = '.md'
    
    def convert(self, markdown_content: str, output_path: Optional[str] = None, **kwargs) -> Dict[str, Any]:
        """
        创建带图片链接的Markdown
        
        Args:
            markdown_content: Markdown内容
            output_path: 输出文件路径
            **kwargs: 其他参数
            
        Returns:
            转换结果字典
        """
        try:
            if not self.validate_input(markdown_content):
                return {
                    "success": False,
                    "error": "无效的Markdown内容"
                }
            
            # 提取图片链接
            image_links = self._extract_image_links(markdown_content)
            
            # 创建带链接的图片Markdown
            linked_markdown = self._create_linked_image_markdown(markdown_content, image_links)
            
            # 确定输出文件名
            filename = output_path or "linked_images.md"
            if not filename.endswith('.md'):
                filename += '.md'
            
            # 确保输出目录存在
            if output_path:
                self.ensure_output_directory(filename)
            
            # 保存文件
            if output_path:
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write(linked_markdown)
            
            return {
                "success": True,
                "message": f"成功创建带链接的图片Markdown，包含 {len(image_links)} 个图片链接",
                "filename": filename,
                "content": linked_markdown,
                "image_links": image_links,
                "total_images": len(image_links)
            }
            
        except Exception as e:
            return self.handle_error(e, "链接图片创建")
    
    def _extract_image_links(self, markdown_content: str) -> List[Dict[str, str]]:
        """提取图片链接"""
        image_links = []
        
        # 匹配Markdown图片语法 ![alt](url)
        pattern = r'!\[([^\]]*)\]\(([^)]+)\)'
        matches = re.findall(pattern, markdown_content)
        
        for alt_text, url in matches:
            image_links.append({
                "alt": alt_text,
                "url": url,
                "type": "markdown_image"
            })
        
        # 匹配HTML img标签
        html_pattern = r'<img[^>]+src=["\']([^"\']+)["\'][^>]*>'
        html_matches = re.findall(html_pattern, markdown_content)
        
        for url in html_matches:
            image_links.append({
                "alt": "",
                "url": url,
                "type": "html_image"
            })
        
        return image_links
    
    def _create_linked_image_markdown(self, markdown_content: str, image_links: List[Dict[str, str]]) -> str:
        """创建带链接的图片Markdown"""
        result = markdown_content
        
        for i, image_link in enumerate(image_links):
            if image_link["type"] == "markdown_image":
                # 将图片转换为带链接的图片
                original = f'![{image_link["alt"]}]({image_link["url"]})'
                linked = f'[![{image_link["alt"]}]({image_link["url"]})]({image_link["url"]})'
                result = result.replace(original, linked)
            elif image_link["type"] == "html_image":
                # 将HTML img标签转换为带链接的Markdown图片
                linked = f'[![Image {i+1}]({image_link["url"]})]({image_link["url"]})'
                result += f"\n\n{linked}"
        
        return result
