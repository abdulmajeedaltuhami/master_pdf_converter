"""
معالج اللغة العربية (Arabic Handler) - V5 Ready
يعالج النصوص العربية: إعادة تشكيل الحروف، عكس الاتجاه، والتنسيق

الكاتب: الأب الروحي ورفيق الدرب
"""

from typing import Optional
from loguru import logger

try:
    import arabic_reshaper
    from bidi.algorithm import get_display
except ImportError:
    arabic_reshaper = None
    get_display = None
    logger.warning("⚠️  مكتبات العربية غير مثبتة. سيتم تعطيل معالجة العربية.")


class ArabicHandler:
    """
    معالج النصوص العربية
    
    المسؤول عن:
    - إعادة تشكيل الحروف العربية (ربط الحروف المقطعة)
    - تطبيق اتجاه RTL (من اليمين لليسار)
    - التعامل مع النصوص الهجينة (عربي + إنجليزي + أرقام)
    
    ملاحظة: هذه الوحدة اختيارية وتُفعّل فقط عند طلب المستخدم
    """
    
    def __init__(self):
        """تهيئة معالج العربية"""
        if arabic_reshaper is None or get_display is None:
            logger.error(
                "❌ مكتبات العربية غير متوفرة. "
                "قم بالتثبيت: pip install arabic-reshaper python-bidi"
            )
            raise ImportError("مكتبات العربية مطلوبة لـ ArabicHandler")
        
        logger.debug("تم تهيئة ArabicHandler")
    
    def process(self, text: str) -> str:
        """
        معالجة النص العربي
        
        Args:
            text: النص الخام
            
        Returns:
            النص بعد المعالجة (مشكّل وجاهز للعرض)
        """
        if not text:
            return ""
        
        try:
            # الخطوة 1: إعادة تشكيل الحروف
            # يربط الحروف العربية المقطعة
            reshaped_text = arabic_reshaper.reshape(text)
            
            # الخطوة 2: تطبيق خوارزمية Bidirectional
            # يعكس الاتجاه ليظهر بشكل صحيح من اليمين لليسار
            bidi_text = get_display(reshaped_text)
            
            logger.debug(f"تمت معالجة النص العربي: {len(bidi_text)} حرف")
            return bidi_text
            
        except Exception as e:
            logger.error(f"❌ فشل في معالجة النص العربي: {e}")
            # في حالة الفشل، نرجع النص الأصلي بدلاً من التوقف
            return text
    
    def process_line(self, line: str) -> str:
        """
        معالجة سطر واحد
        
        مفيد عند الحاجة لمعالجة سطر بسطر
        
        Args:
            line: السطر الخام
            
        Returns:
            السطر بعد المعالجة
        """
        return self.process(line)
    
    def is_arabic_text(self, text: str) -> bool:
        """
        التحقق مما إذا كان النص يحتوي على أحرف عربية
        
        Args:
            text: النص للفحص
            
        Returns:
            True إذا كان يحتوي على عربية
        """
        if not text:
            return False
        
        # نطاق الأحرف العربية في Unicode
        arabic_range = range(0x0600, 0x06FF)
        
        for char in text:
            if ord(char) in arabic_range:
                return True
        
        return False
    
    def detect_direction(self, text: str) -> str:
        """
        اكتشاف اتجاه النص
        
        Args:
            text: النص
            
        Returns:
            'rtl' أو 'ltr'
        """
        if self.is_arabic_text(text):
            return 'rtl'
        return 'ltr'
