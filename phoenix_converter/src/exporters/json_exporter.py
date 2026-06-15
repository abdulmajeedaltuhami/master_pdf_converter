"""
مصدّر JSON (JSON Exporter)
يُخرج البيانات بصيغة JSON مهيكلة مع البيانات الوصفية

الكاتب: الأب الروحي ورفيق الدرب
"""

import json
from pathlib import Path
from typing import Dict, Any
from datetime import datetime
from loguru import logger


class JsonExporter:
    """
    مصدّر JSON
    
    يحول البيانات إلى ملف JSON (.json)
    مع هيكلية واضحة وبيانات وصفية كاملة
    """
    
    def __init__(self):
        """تهيئة المصدّر"""
        logger.debug("تم تهيئة JsonExporter")
    
    def export(self, data: Dict[str, Any], output_path: Path) -> bool:
        """
        تصدير البيانات إلى ملف JSON
        
        Args:
            data: البيانات المجمعة من Orchestrator
            output_path: مسار الملف الناتج
            
        Returns:
            True إذا نجح التصدير، False otherwise
        """
        try:
            logger.info(f"📝 جاري الكتابة إلى: {output_path.name}")
            
            # إضافة بيانات وصفية إضافية
            enhanced_data = self._enhance_metadata(data)
            
            # كتابة الملف بتنسيق جميل (Pretty Print)
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(
                    enhanced_data,
                    f,
                    ensure_ascii=False,  # للحفاظ على الأحرف العربية
                    indent=2,  # تنسيق بمسافتين
                    sort_keys=False  # عدم فرز المفاتيح
                )
            
            logger.success(f"✅ تم حفظ ملف JSON: {output_path}")
            return True
            
        except Exception as e:
            logger.error(f"❌ فشل في تصدير JSON: {e}", exc_info=True)
            return False
    
    def _enhance_metadata(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        إضافة بيانات وصفية إضافية للهيكل
        
        Args:
            data: البيانات الأصلية
            
        Returns:
            بيانات موسعة مع معلومات إضافية
        """
        enhanced = {
            'metadata': {
                'source_file': data.get('source_file', 'Unknown'),
                'total_pages': data.get('total_pages', 0),
                'arabic_mode': data.get('arabic_mode', False),
                'output_format': data.get('output_format', 'json'),
                'export_timestamp': datetime.now().isoformat(),
                'converter_version': '1.0.0',
                'converter_name': 'Phoenix PDF Converter'
            },
            'content': {
                'pages': data.get('pages', []),
                'full_text': data.get('full_text', '')
            },
            'statistics': self._calculate_statistics(data)
        }
        
        return enhanced
    
    def _calculate_statistics(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        حساب إحصائيات بسيطة عن المحتوى
        
        Args:
            data: البيانات
            
        Returns:
            قاموس بالإحصائيات
        """
        pages = data.get('pages', [])
        
        total_chars = sum(len(page.get('text', '')) for page in pages)
        total_words = sum(len(page.get('text', '').split()) for page in pages)
        avg_chars_per_page = total_chars / len(pages) if pages else 0
        
        return {
            'total_characters': total_chars,
            'total_words': total_words,
            'average_characters_per_page': round(avg_chars_per_page, 2),
            'pages_with_content': len([p for p in pages if p.get('text')])
        }
