"""
معالج النصوص (Text Cleaner)
ينظف النصوص المستخرجة من الرموز غير المرغوب فيها والمسافات الزائدة

الكاتب: الأب الروحي ورفيق الدرب
"""

import re
from loguru import logger


class TextCleaner:
    """
    منظف النصوص
    
    المسؤول عن:
    - إزالة المسافات الزائدة
    - إزالة الأحرف غير المطبوعة
    - تطبيع الأسطر الجديدة
    - إزالة الرموز الخاصة غير الضرورية
    """
    
    def __init__(self):
        """تهيئة المنظف"""
        logger.debug("تم تهيئة TextCleaner")
    
    def clean(self, text: str) -> str:
        """
        تنظيف النص
        
        Args:
            text: النص الخام
            
        Returns:
            النص بعد التنظيف
        """
        if not text:
            return ""
        
        # 1. إزالة المسافات البيضاء في البداية والنهاية لكل سطر
        lines = text.split('\n')
        cleaned_lines = [line.strip() for line in lines]
        
        # 2. إعادة تجميع الأسطر
        text = '\n'.join(cleaned_lines)
        
        # 3. استبدال مسافات متعددة بمسافة واحدة
        text = re.sub(r' +', ' ', text)
        
        # 4. إزالة الأسطر الفارغة المتتالية (أكثر من سطر فارغ واحد)
        text = re.sub(r'\n\s*\n\s*\n', '\n\n', text)
        
        # 5. إزالة الأحرف غير المطبوعة (ما عدا الأسطر الجديدة والتابات)
        # نحتفظ بـ \n و \t فقط
        text = re.sub(r'[^\S\n\t]', '', text)
        
        # 6. تطبيع الأسطر الجديدة
        # تحويل \r\n و \r إلى \n
        text = text.replace('\r\n', '\n').replace('\r', '\n')
        
        # 7. إزالة المسافات في بداية ونهاية النص ككل
        text = text.strip()
        
        logger.debug(f"تم تنظيف النص: {len(text)} حرف")
        return text
    
    def clean_aggressive(self, text: str) -> str:
        """
        تنظيف عدواني - لإزالة كل الرموز الخاصة
        
        يستخدم عند الحاجة لنص نقي جداً
        
        Args:
            text: النص الخام
            
        Returns:
            نص نظيف جداً
        """
        # تنظيف أساسي أولاً
        text = self.clean(text)
        
        # إزالة كل ما عدا الأحرف، الأرقام، والمسافات
        text = re.sub(r'[^\w\s\n]', '', text, flags=re.UNICODE)
        
        # إزالة الأرقام إذا كانت غير مرغوبة (اختياري)
        # text = re.sub(r'\d+', '', text)
        
        return text
    
    def normalize_whitespace(self, text: str) -> str:
        """
        تطبيع المسافات البيضاء فقط
        
        Args:
            text: النص
            
        Returns:
            نص بمسافات طبيعية
        """
        # استبدال التابات بمسافات
        text = text.replace('\t', '    ')
        
        # استبدال مسافات متعددة بمسافة واحدة
        text = re.sub(r' +', ' ', text)
        
        return text
