"""
مصدّر Markdown (Markdown Exporter)
يُخرج النص بصيغة Markdown مع تنسيق أساسي

الكاتب: الأب الروحي ورفيق الدرب
"""

from pathlib import Path
from typing import Dict, Any
from loguru import logger


class MarkdownExporter:
    """
    مصدّر Markdown
    
    يحول البيانات إلى ملف Markdown (.md)
    مع تنسيق للعناوين والفقرات
    """
    
    def __init__(self):
        """تهيئة المصدّر"""
        logger.debug("تم تهيئة MarkdownExporter")
    
    def export(self, data: Dict[str, Any], output_path: Path) -> bool:
        """
        تصدير البيانات إلى ملف Markdown
        
        Args:
            data: البيانات المجمعة من Orchestrator
            output_path: مسار الملف الناتج
            
        Returns:
            True إذا نجح التصدير، False otherwise
        """
        try:
            logger.info(f"📝 جاري الكتابة إلى: {output_path.name}")
            
            # بناء محتوى Markdown
            md_content = self._build_markdown(data)
            
            # كتابة الملف
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(md_content)
            
            logger.success(f"✅ تم حفظ ملف Markdown: {output_path}")
            return True
            
        except Exception as e:
            logger.error(f"❌ فشل في تصدير Markdown: {e}", exc_info=True)
            return False
    
    def _build_markdown(self, data: Dict[str, Any]) -> str:
        """
        بناء محتوى Markdown
        
        Args:
            data: البيانات
            
        Returns:
            نص Markdown منسق
        """
        lines = []
        
        # العنوان الرئيسي
        lines.append(f"# {data.get('source_file', 'Unknown')}")
        lines.append("")
        
        # معلومات وصفية
        lines.append("## 📋 معلومات المستند")
        lines.append("")
        lines.append(f"- **الملف الأصلي:** {data.get('source_file', 'Unknown')}")
        lines.append(f"- **عدد الصفحات:** {data.get('total_pages', 0)}")
        lines.append(f"- **معالجة عربية:** {'نعم ✅' if data.get('arabic_mode') else 'لا ❌'}")
        lines.append("")
        
        # خط فاصل
        lines.append("---")
        lines.append("")
        
        # المحتوى حسب الصفحات
        lines.append("## 📄 المحتوى")
        lines.append("")
        
        pages = data.get('pages', [])
        for page_data in pages:
            page_num = page_data.get('page_number', 0)
            text = page_data.get('text', '')
            
            # عنوان الصفحة
            lines.append(f"### صفحة {page_num}")
            lines.append("")
            
            # النص (كفقرة)
            if text:
                lines.append(text)
                lines.append("")
            
            # فاصل بين الصفحات
            lines.append("---")
            lines.append("")
        
        return "\n".join(lines)
