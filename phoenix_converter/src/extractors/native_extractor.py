"""
المستخرج الأساسي (Native Extractor) - V1
يستخدم PyMuPDF لاستخراج النصوص من ملفات PDF الأصلية

الكاتب: الأب الروحي ورفيق الدرب
"""

from typing import Optional, Dict, Any, List
from pathlib import Path
from loguru import logger

try:
    import fitz  # PyMuPDF
except ImportError:
    logger.error("❌ مكتبة PyMuPDF غير مثبتة. قم بتثبيتها: pip install PyMuPDF")
    raise


class NativeExtractor:
    """
    مستخرج النصوص الأصلي من ملفات PDF
    
    يستخدم PyMuPDF (fitz) لاستخراج النصوص مع الحفاظ على الإحداثيات
    """
    
    def __init__(self):
        """تهيئة المستخرج"""
        self.doc: Optional[fitz.Document] = None
        self.pdf_path: Optional[Path] = None
        logger.debug("تم تهيئة NativeExtractor")
    
    def open(self, pdf_path: Path) -> bool:
        """
        فتح ملف PDF
        
        Args:
            pdf_path: مسار الملف
            
        Returns:
            True إذا نجح الفتح، False otherwise
        """
        try:
            logger.debug(f"جاري فتح الملف: {pdf_path}")
            self.doc = fitz.open(pdf_path)
            self.pdf_path = pdf_path
            logger.info(f"✅ تم فتح الملف بنجاح: {pdf_path.name}")
            return True
        except Exception as e:
            logger.error(f"❌ فشل فتح الملف: {e}")
            return False
    
    def close(self):
        """إغلاق ملف PDF وتحرير الموارد"""
        if self.doc:
            self.doc.close()
            self.doc = None
            logger.debug("تم إغلاق ملف PDF")
    
    def get_page_count(self) -> int:
        """
        الحصول على عدد الصفحات
        
        Returns:
            عدد الصفحات
        """
        if not self.doc:
            return 0
        return len(self.doc)
    
    def extract_page(self, page_num: int) -> str:
        """
        استخراج النص من صفحة محددة
        
        Args:
            page_num: رقم الصفحة (0-indexed)
            
        Returns:
            النص المستخرج
            
        Raises:
            ValueError: إذا كان رقم الصفحة غير صالح
            RuntimeError: إذا لم يكن الملف مفتوحاً
        """
        if not self.doc:
            raise RuntimeError("لم يتم فتح أي ملف PDF")
        
        if page_num < 0 or page_num >= len(self.doc):
            raise ValueError(f"رقم الصفحة غير صالح: {page_num}")
        
        try:
            page = self.doc[page_num]
            
            # استخدام "blocks" للحصول على معلومات مفصلة عن الموقع
            # هذا سيساعد لاحقاً في إعادة بناء الجداول (V2+)
            blocks = page.get_text("blocks", flags=fitz.TEXT_PRESERVE_WHITESPACE)
            
            # فرز الكتل حسب الموقع (Y ثم X)
            # هذا يضمن التدفق المنطقي للنص
            sorted_blocks = self._sort_blocks(blocks)
            
            # تجميع النصوص
            text_lines = []
            for block in sorted_blocks:
                # block[4] يحتوي على النص
                if block[4].strip():
                    text_lines.append(block[4].strip())
            
            full_text = "\n".join(text_lines)
            
            logger.debug(f"تم استخراج {len(full_text)} حرف من الصفحة {page_num + 1}")
            return full_text
            
        except Exception as e:
            logger.error(f"❌ فشل استخراج الصفحة {page_num + 1}: {e}")
            return ""
    
    def _sort_blocks(self, blocks: List) -> List:
        """
        فرز الكتل النصية حسب الموقع
        
        الخوارزمية:
        1. تجميع الكتل المتقاربة في المحور Y (نفس السطر)
        2. فرز المجموعات من الأعلى للأسفل
        3. داخل كل مجموعة، فرز الكتل من اليسار لليمين
        
        Args:
            blocks: قائمة الكتل من PyMuPDF
            
        Returns:
            قائمة الكتل المرتبة
        """
        if not blocks:
            return []
        
        # Threshold لتجميع الكتل في نفس السطر (10 نقاط)
        y_threshold = 10
        
        # فرز أولي حسب Y
        blocks_sorted_y = sorted(blocks, key=lambda b: b[1])  # b[1] = y0
        
        # تجميع في أسطر
        lines = []
        current_line = [blocks_sorted_y[0]]
        current_y = blocks_sorted_y[0][1]
        
        for block in blocks_sorted_y[1:]:
            if abs(block[1] - current_y) <= y_threshold:
                # نفس السطر
                current_line.append(block)
            else:
                # سطر جديد
                # فرز الكتل في السطر الحالي حسب X
                current_line.sort(key=lambda b: b[0])  # b[0] = x0
                lines.append(current_line)
                current_line = [block]
                current_y = block[1]
        
        # إضافة آخر سطر
        current_line.sort(key=lambda b: b[0])
        lines.append(current_line)
        
        # تسطيح القائمة
        sorted_blocks = [block for line in lines for block in line]
        
        return sorted_blocks
    
    def extract_all(self) -> Dict[str, Any]:
        """
        استخراج كل الصفحات دفعة واحدة
        
        Returns:
            قاموس يحتوي على جميع البيانات
        """
        if not self.doc:
            raise RuntimeError("لم يتم فتح أي ملف PDF")
        
        all_data = {
            'source': str(self.pdf_path),
            'pages': [],
            'full_text': ''
        }
        
        for page_num in range(len(self.doc)):
            text = self.extract_page(page_num)
            all_data['pages'].append({
                'page_number': page_num + 1,
                'text': text
            })
            all_data['full_text'] += text + "\n\n"
        
        return all_data
