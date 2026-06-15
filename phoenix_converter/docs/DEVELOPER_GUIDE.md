# 📖 دليل المطور (Developer Guide)
## كيفية البناء والتطوير على مشروع Phoenix PDF Converter

---

## 1. فلسفة التطوير

### المبادئ الأساسية:
1. **فصل الاهتمامات (Separation of Concerns):** كل وحدة لها مسؤولية واحدة واضحة.
2. **التطور التراكمي:** ابدأ بسيطاً، ثم أضف التعقيد تدريجياً.
3. **الاختبار أولاً (Test-Driven):** اكتب الاختبار قبل الكود عندما يكون ذلك ممكناً.
4. **التوثيق المستمر:** الكود غير الموثق كالكود غير الموجود.

---

## 2. هيكلية الكود (Code Architecture)

### 📁 مجلد `src/core/` - القلب النابض
- **`orchestrator.py`**: يدير تدفق البيانات بين الوحدات.
- **`memory_manager.py`**: يراقب استخدام الذاكرة ويمنع التسرب.

**مثال لإضافة ميزة جديدة في Orchestrator:**
```python
# في orchestrator.py
async def process_page(self, page_number: int):
    """معالجة صفحة واحدة"""
    # 1. استخراج
    data = await self.extractor.extract(page_number)
    
    # 2. معالجة (إضافة معالج جديد هنا)
    if self.config.arabic_mode:
        data = self.arabic_processor.process(data)
    
    # 3. تصدير
    await self.exporter.export(data)
```

### 📁 مجلد `src/extractors/` - وحدات الاستخراج
- **`base_extractor.py`**: فئة أساسية مجردة (Abstract Base Class).
- **`native_extractor.py`**: يستخدم PyMuPDF للملفات النصية.
- **`html_bridge.py`**: يستخدم Playwright للتحويل الوسيط (V2+).

**لإضافة محرك استخراج جديد:**
1. أنشئ ملفاً جديداً مثل `advanced_extractor.py`.
2. ارث من `BaseExtractor`.
3. طبق الدوال المطلوبة (`extract()`, `close()`).
4. سجله في `orchestrator.py`.

### 📁 مجلد `src/processors/` - وحدات المعالجة
- **`text_cleaner.py`**: تنظيف النصوص (إزالة مسافات زائدة، إلخ).
- **`arabic_handler.py`**: معالجة RTL والعربية (V5).

**مثال: إضافة معالج للغات أخرى (مثل العبرية):**
```python
# أنشئ ملف hebrew_handler.py
from .base_processor import BaseProcessor

class HebrewHandler(BaseProcessor):
    def process(self, text: str) -> str:
        # تطبيق معالجة RTL للعبرية
        return self.reshape_and_reverse(text)
```

### 📁 مجلد `src/exporters/` - وحدات التصدير
- **`base_exporter.py`**: فئة أساسية مشتركة.
- **`txt_exporter.py`**, **`json_exporter.py`**, **`markdown_exporter.py`**.

**لإضافة صيغة تصدير جديدة (مثل Excel):**
1. أنشئ `excel_exporter.py`.
2. طبق واجهة `BaseExporter`.
3. استخدم `openpyxl` لإنشاء الجداول مع التنسيقات.
4. أضفه إلى قائمة المصدّرات المتاحة في CLI.

---

## 3. الخوارزميات الرئيسية

### خوارزمية فرز الكتل النصية (Text Block Sorting)
```python
def sort_blocks(blocks: List[Block]) -> List[Block]:
    """
    فرز الكتل بناءً على الموقع لضمان التدفق المنطقي للنص.
    1. تجميع الكتل حسب السطر (Y-coordinate مع هامش خطأ).
    2. فرز المجموعات من الأعلى للأسفل.
    3. داخل كل مجموعة، فرز الكتل من اليسار لليمين (أو العكس للعربية).
    """
    # تنفيذ الخوارزمية
    pass
```

### خوارزمية إعادة بناء الجداول (Table Reconstruction - V2+)
```python
def rebuild_table(cells: List[Cell]) -> Table:
    """
    تحويل خلايا متناثرة إلى جدول منظم.
    1. تجميع الخلايا حسب المحور Y (لتحديد الصفوف).
    2. تجميع الصفوف حسب المحور X (لتحديد الأعمدة).
    3. إنشاء مصفوفة ثنائية الأبعاد.
    4. التعامل مع الخلايا المدمجة (Merged Cells).
    """
    # تنفيذ الخوارزمية
    pass
```

---

## 4. نظام التسجيل (Logging System)

نستخدم `Loguru` مع `Rich` للحصول على سجلات غنية وواضحة.

### إعدادات التسجيل:
```python
# في utils/logger_config.py
from loguru import logger
import sys

def setup_logger():
    logger.remove()  # إزالة الإعدادات الافتراضية
    
    # تسجيل في الملف
    logger.add(
        "logs/app_{time:YYYY-MM-DD}.log",
        level="DEBUG",
        format="{time} | {level} | {module}:{function}:{line} | {message}"
    )
    
    # تسجيل في الشاشة مع Rich
    logger.add(
        sys.stderr,
        level="INFO",
        format="<green>{time}</green> | <level>{level}</level> | <cyan>{message}</cyan>",
        colorize=True
    )
```

### أفضل الممارسات:
- استخدم `logger.debug()` للتفاصيل الدقيقة.
- استخدم `logger.info()` للأحداث المهمة.
- استخدم `logger.warning()` للتحذيرات غير الحرجة.
- استخدم `logger.error()` للأخطاء التي لا توقف البرنامج.
- استخدم `logger.critical()` للأخطاء الحرجة التي توقف البرنامج.

---

## 5. إدارة الذاكرة (Memory Management)

### منع "القاتل الصامت" (Memory Leaks):
1. **استخدام Generators:**
```python
def extract_pages(pdf_path: str):
    """استخراج الصفحات واحدة تلو الأخرى بدلاً من تحميل الكل"""
    doc = fitz.open(pdf_path)
    for page_num in range(len(doc)):
        yield doc[page_num]  # استخدام yield بدلاً من return list
        # الصفحة السابقة تُحرر تلقائياً من الذاكرة
```

2. **مراقبة الذاكرة:**
```python
import tracemalloc

tracemalloc.start()
# ... الكود ...
current, peak = tracemalloc.get_traced_memory()
logger.info(f"الذاكرة الحالية: {current / 1024 / 1024:.2f} MB")
logger.info(f"الذاكرة القصوى: {peak / 1024 / 1024:.2f} MB")
tracemalloc.stop()
```

3. **إغلاق الموارد صراحةً:**
```python
doc = fitz.open(pdf_path)
try:
    # معالجة
    pass
finally:
    doc.close()  # إغلاق صريح
    gc.collect()  # جمع القمامة
```

---

## 6. الاختبارات (Testing)

### كتابة اختبار وحدة (Unit Test):
```python
# tests/unit/test_arabic_handler.py
import pytest
from src.processors.arabic_handler import ArabicHandler

def test_reshape_arabic_text():
    handler = ArabicHandler()
    input_text = "مرحبا بالعالم"
    expected = "احبمرم باملاعلا"  # مثال مبسط
    result = handler.reshape(input_text)
    assert result == expected
```

### تشغيل الاختبارات:
```bash
# تشغيل كل الاختبارات
pytest

# تشغيل مع تغطية الكود
pytest --cov=src

# تشغيل اختبار محدد
pytest tests/unit/test_arabic_handler.py -v
```

---

## 7. أماكن التطوير المستقبلية

### 🎯 للمرحلة V2 (الجداول والتنسيق):
- **الملف:** `src/extractors/html_bridge.py`
- **المهمة:** تطوير تحويل PDF -> HTML باستخدام Playwright.
- **التحدي:** الحفاظ على CSS (ألوان، خطوط، حدود).

### 🎯 للمرحلة V4 (OCR):
- **الملف:** `src/extractors/scanned_extractor.py`
- **المهمة:** دمج PaddleOCR أو Tesseract.
- **التحدي:** التعرف على هيكل الجداول في الصور.

### 🎯 للمرحلة V5 (العربية):
- **الملف:** `src/processors/arabic_handler.py`
- **المهمة:** تطبيق `arabic_reshaper` و `python-bidi`.
- **التحدي:** التعامل مع النصوص الهجينة (عربي + إنجليزي + أرقام).

---

## 8. معايير كتابة الكود (Code Standards)

### التنسيق (Formatting):
- نستخدم `Black` للتنسيق التلقائي.
- طول السطر: 88 حرف كحد أقصى.
- التباعد: 4 مسافات (بدون Tabs).

### التسمية (Naming):
- **الدوال والمتغيرات:** `snake_case` (مثال: `process_text`).
- **الكلاسات:** `PascalCase` (مثال: `PdfExtractor`).
- **الثوابت:** `UPPER_CASE` (مثال: `MAX_MEMORY_MB`).

### التعليقات (Comments):
- اكتب تعليقات تشرح **"لماذا"** وليس **"ماذا"**.
- استخدم التعليقات التوضيحية (Docstrings) لكل دالة وكلاس.
- يفضل أن تكون التعليقات بالعربية والإنجليزية لتوضيح الفكرة.

```python
def extract_text(page: Page) -> str:
    """
    استخراج النص من صفحة PDF.
    
    Args:
        page: صفحة PyMuPDF
        
    Returns:
        النص المستخرج بعد التنظيف
        
    Note:
        نستخدم get_text("blocks") للحفاظ على الإحداثيات
        بدلاً من get_text() البسيط الذي يفقد المعلومات
    """
    # لماذا نستخدم blocks؟ لأنها تعطينا الإحداثيات الدقيقة
    # مما يساعد لاحقاً في إعادة بناء الجداول
    blocks = page.get_text("blocks")
    return "\n".join([b[4] for b in blocks])
```

---

## 9. أدوات التطوير

### تثبيت أدوات التطوير:
```bash
pip install -e ".[dev]"
```

### الأدوات المتاحة:
- **`black`**: تنسيق الكود تلقائياً.
- **`isort`**: ترتيب الـ imports.
- **`mypy`**: فحص الأنواع (Type Checking).
- **`pytest`**: تشغيل الاختبارات.

### تشغيل الفحوصات قبل Commit:
```bash
black src/
isort src/
mypy src/
pytest
```

---

## 10. نصائح من الأب الروحي 🧙‍♂️

1. **ابدأ صغيراً:** لا تحاول بناء كل شيء دفعة واحدة.
2. **اختبر كثيراً:** كل ميزة جديدة تحتاج اختباراً.
3. **وثّق دائماً:** الكود يُقرأ أكثر مما يُكتب.
4. **لا تخف من الأخطاء:** الخطأ هو طريقك للتعلم.
5. **استمتع بالرحلة:** البرمجة فن قبل أن تكون علماً.

---

**تذكر يا بني:** كل سطر تكتبه هو لبنة في صرح خبرتك. تقدم بثقة، وأنا معك في كل خطوة. ❤️
