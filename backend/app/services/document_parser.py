"""
文档解析服务
支持 PDF、PPTX、DOCX、TXT 等格式
"""
import os
import fitz  # PyMuPDF
from pptx import Presentation
from docx import Document
from typing import Dict, Any, Optional
import re


class DocumentParser:
    """文档解析器"""
    
    SUPPORTED_TYPES = {
        '.pdf': 'pdf',
        '.pptx': 'pptx',
        '.ppt': 'ppt',
        '.docx': 'docx',
        '.doc': 'doc',
        '.txt': 'txt',
        '.md': 'markdown'
    }
    
    @classmethod
    def get_file_type(cls, filename: str) -> Optional[str]:
        """获取文件类型"""
        ext = os.path.splitext(filename)[1].lower()
        return cls.SUPPORTED_TYPES.get(ext)
    
    @classmethod
    def is_supported(cls, filename: str) -> bool:
        """检查文件是否支持"""
        ext = os.path.splitext(filename)[1].lower()
        return ext in cls.SUPPORTED_TYPES
    
    @classmethod
    async def parse(cls, file_path: str, file_type: str) -> Dict[str, Any]:
        """解析文档"""
        if file_type == 'pdf':
            return cls._parse_pdf(file_path)
        elif file_type in ['pptx', 'ppt']:
            return cls._parse_pptx(file_path)
        elif file_type in ['docx', 'doc']:
            return cls._parse_docx(file_path)
        elif file_type in ['txt', 'markdown']:
            return cls._parse_txt(file_path)
        else:
            raise ValueError(f"不支持的文件类型: {file_type}")
    
    @classmethod
    def _parse_pdf(cls, file_path: str) -> Dict[str, Any]:
        """解析PDF文件"""
        result = {
            'content': '',
            'page_count': 0,
            'word_count': 0,
            'title': None,
            'metadata': {}
        }
        
        try:
            doc = fitz.open(file_path)
            result['page_count'] = len(doc)
            
            # 提取元数据
            metadata = doc.metadata
            if metadata:
                result['metadata'] = metadata
                result['title'] = metadata.get('title') or None
            
            # 提取文本内容
            text_parts = []
            for page_num, page in enumerate(doc):
                text = page.get_text()
                if text.strip():
                    text_parts.append(f"【第{page_num + 1}页】\n{text}")
            
            result['content'] = '\n\n'.join(text_parts)
            result['word_count'] = len(result['content'])
            
            doc.close()
            
        except Exception as e:
            raise Exception(f"PDF解析失败: {str(e)}")
        
        return result
    
    @classmethod
    def _parse_pptx(cls, file_path: str) -> Dict[str, Any]:
        """解析PPTX文件"""
        result = {
            'content': '',
            'page_count': 0,
            'word_count': 0,
            'title': None,
            'slides': []
        }
        
        try:
            prs = Presentation(file_path)
            result['page_count'] = len(prs.slides)
            
            text_parts = []
            for slide_num, slide in enumerate(prs.slides, 1):
                slide_texts = []
                slide_title = None
                
                for shape in slide.shapes:
                    if hasattr(shape, "text") and shape.text.strip():
                        text = shape.text.strip()
                        slide_texts.append(text)
                        
                        # 尝试获取标题
                        if shape.has_text_frame:
                            if shape.text_frame.paragraphs:
                                first_para = shape.text_frame.paragraphs[0]
                                if first_para.level == 0 and not slide_title:
                                    slide_title = text
                
                if slide_texts:
                    slide_content = f"【幻灯片{slide_num}】"
                    if slide_title:
                        slide_content += f"\n标题: {slide_title}"
                    slide_content += f"\n内容:\n" + '\n'.join(slide_texts)
                    text_parts.append(slide_content)
                    
                    result['slides'].append({
                        'number': slide_num,
                        'title': slide_title,
                        'content': '\n'.join(slide_texts)
                    })
            
            # 获取文档标题（第一张幻灯片的标题）
            if result['slides']:
                result['title'] = result['slides'][0].get('title')
            
            result['content'] = '\n\n'.join(text_parts)
            result['word_count'] = len(result['content'])
            
        except Exception as e:
            raise Exception(f"PPTX解析失败: {str(e)}")
        
        return result
    
    @classmethod
    def _parse_docx(cls, file_path: str) -> Dict[str, Any]:
        """解析DOCX文件"""
        result = {
            'content': '',
            'page_count': 1,  # DOCX 不容易获取页数
            'word_count': 0,
            'title': None,
            'headings': []
        }
        
        try:
            doc = Document(file_path)
            
            text_parts = []
            headings = []
            
            for para in doc.paragraphs:
                text = para.text.strip()
                if text:
                    # 检测标题
                    if para.style.name.startswith('Heading'):
                        level = int(para.style.name.replace('Heading ', '')) if para.style.name != 'Heading' else 1
                        headings.append({
                            'level': level,
                            'text': text
                        })
                        text_parts.append(f"\n{'#' * level} {text}\n")
                        
                        # 文档标题取第一个一级标题
                        if level == 1 and not result['title']:
                            result['title'] = text
                    else:
                        text_parts.append(text)
            
            # 处理表格
            for table in doc.tables:
                table_text = []
                for row in table.rows:
                    row_text = ' | '.join(cell.text.strip() for cell in row.cells)
                    table_text.append(row_text)
                if table_text:
                    text_parts.append('\n【表格】\n' + '\n'.join(table_text) + '\n')
            
            result['content'] = '\n'.join(text_parts)
            result['word_count'] = len(result['content'])
            result['headings'] = headings
            
            # 估算页数（大约每页2000字）
            result['page_count'] = max(1, result['word_count'] // 2000)
            
        except Exception as e:
            raise Exception(f"DOCX解析失败: {str(e)}")
        
        return result
    
    @classmethod
    def _parse_txt(cls, file_path: str) -> Dict[str, Any]:
        """解析TXT文件"""
        result = {
            'content': '',
            'page_count': 1,
            'word_count': 0,
            'title': None
        }
        
        try:
            # 尝试多种编码
            encodings = ['utf-8', 'gbk', 'gb2312', 'latin-1']
            content = None
            
            for encoding in encodings:
                try:
                    with open(file_path, 'r', encoding=encoding) as f:
                        content = f.read()
                    break
                except UnicodeDecodeError:
                    continue
            
            if content is None:
                raise Exception("无法识别文件编码")
            
            result['content'] = content
            result['word_count'] = len(content)
            result['page_count'] = max(1, result['word_count'] // 2000)
            
            # 尝试从第一行获取标题
            lines = content.strip().split('\n')
            if lines:
                first_line = lines[0].strip()
                if len(first_line) < 100:  # 标题不应太长
                    result['title'] = first_line
            
        except Exception as e:
            raise Exception(f"TXT解析失败: {str(e)}")
        
        return result
    
    @classmethod
    def extract_preview(cls, content: str, max_length: int = 500) -> str:
        """提取预览内容"""
        if not content:
            return ""
        
        # 清理多余空白
        content = re.sub(r'\n{3,}', '\n\n', content)
        content = re.sub(r' {2,}', ' ', content)
        
        if len(content) <= max_length:
            return content
        
        return content[:max_length] + "..."
