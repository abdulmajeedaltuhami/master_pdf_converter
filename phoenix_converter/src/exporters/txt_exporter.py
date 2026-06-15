"""
مصدّر TXT (TXT Exporter)
يُخرج النص بصيغة نصية بسيطة

الكاتب: الأب الروحي ورفيق الدرب
"""

from pathlib import Path
from typing import Dict, Any
from loguru import logger


class TxtExporter:
    """
    مصدّر النصوص البسيطة
    
    يحول البيانات إلى ملف نصي (.txt)
    """
    
    def __init__(self):
        """تهيئة المصدّر"""
        logger.debug("تم تهيئة TxtExporter")
    
    def export(self, data: Dict[str, Any], output_path: Path) -> bool:
        """
        تصدير البيانات إلى ملف TXT
        
        Args:
            data: البيانات المجمعة من Orchestrator
            output_path: مسار الملف الناتج
            
        Returns:
            True إذا نجح التصدير، False otherwise
        """
        try:
            logger.info(f"📝 جاري الكتابة إلى: {output_path.name}")
            
            # استخراج النص الكامل
            full_text = data.get('full_text', '')
            
            # إضافة معلومات رأسية اختيارية
            header = self._create_header(data)
            
            # كتابة الملف
            with open(output_path, 'w', encoding='utf-8') as f:
                if header:
                    f.write(header)
                    f.write("\n" + "="*50 + "\n\n")
                f.write(full_text)
            
            logger.success(f"✅ تم حفظ ملف TXT: {output_path}")
            return True
            
        except Exception as e:
            logger.error(f"❌ فشل في تصدير TXT: {e}", exc_info=True)
            return False
    
    def _create_header(self, data: Dict[str, Any]) -> str:
        """
        إنشاء رأس للملف يحتوي على معلومات وصفية
        
        Args:
            data: البيانات
            
        Returns:
            نص الرأس
        """
        lines = [
            f"المصدر: {data.get('source_file', 'Unknown')}",
            f"عدد الصفحات: {data.get('total_pages', 0)}",
            f"وضع العربية: {'نعم' if data.get('arabic_mode') else 'لا'}",
        ]
        
        return "\n".join(lines)
