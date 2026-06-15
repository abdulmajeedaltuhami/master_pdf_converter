"""
المنسق الرئيسي (Orchestrator)
يدير تدفق البيانات بين وحدات الاستخراج، المعالجة، والتصدير

الكاتب: الأب الروحي ورفيق الدرب
"""

from typing import Dict, Any, Optional
from pathlib import Path
from loguru import logger
from rich.progress import Progress, SpinnerColumn, BarColumn, TextColumn, TimeElapsedColumn, TaskProgressColumn

from src.extractors.native_extractor import NativeExtractor
from src.processors.text_cleaner import TextCleaner
from src.processors.arabic_handler import ArabicHandler
from src.exporters.txt_exporter import TxtExporter
from src.exporters.markdown_exporter import MarkdownExporter
from src.exporters.json_exporter import JsonExporter


class Orchestrator:
    """
    المنسق الرئيسي للبرنامج
    
    المسؤول عن:
    - إدارة دورة حياة المعالجة
    - التنسيق بين الوحدات المختلفة
    - مراقبة التقدم والأداء
    """
    
    def __init__(
        self,
        pdf_path: str,
        arabic_mode: bool = False,
        output_format: str = "json",
        output_dir: str = "output"
    ):
        """
        تهيئة المنسق
        
        Args:
            pdf_path: مسار ملف PDF
            arabic_mode: هل تم تفعيل وضع العربية؟
            output_format: صيغة الإخراج (txt, md, json)
            output_dir: مجلد الإخراج
        """
        self.pdf_path = Path(pdf_path)
        self.arabic_mode = arabic_mode
        self.output_format = output_format.lower()
        self.output_dir = Path(output_dir)
        
        # إنشاء مجلد الإخراج إذا لم يكن موجوداً
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # تهيئة الوحدات
        self.extractor = NativeExtractor()
        self.text_cleaner = TextCleaner()
        self.arabic_handler = ArabicHandler() if arabic_mode else None
        
        # تهيئة المصدّرات
        self.exporters = {
            'txt': TxtExporter(),
            'md': MarkdownExporter(),
            'json': JsonExporter()
        }
        
        logger.debug(f"تم تهيئة Orchestrator للملف: {self.pdf_path.name}")
    
    def process(self) -> bool:
        """
        بدء عملية المعالجة الكاملة
        
        Returns:
            True إذا نجحت العملية، False otherwise
        """
        logger.info("🚀 بدء عملية المعالجة...")
        
        try:
            # فتح ملف PDF
            logger.info(f"📖 فتح ملف PDF: {self.pdf_path.name}")
            self.extractor.open(self.pdf_path)
            
            # الحصول على عدد الصفحات
            total_pages = self.extractor.get_page_count()
            logger.info(f"📄 عدد الصفحات: {total_pages}")
            
            # تخزين البيانات المستخرجة
            all_pages_data = []
            
            # معالجة الصفحات مع شريط تقدم تفاعلي
            with Progress(
                SpinnerColumn(),
                TextColumn("[progress.description]{task.description}"),
                BarColumn(),
                TaskProgressColumn(),
                TimeElapsedColumn(),
                console=None,  # سيتم تعيينه لاحقاً
                expand=True
            ) as progress:
                
                task = progress.add_task(
                    f"معالجة صفحات {self.pdf_path.name}",
                    total=total_pages
                )
                
                for page_num in range(total_pages):
                    # تحديث وصف المهمة
                    progress.update(
                        task,
                        description=f"معالجة الصفحة {page_num + 1} من {total_pages}"
                    )
                    
                    # استخراج الصفحة
                    page_data = self._process_single_page(page_num)
                    all_pages_data.append(page_data)
                    
                    # تحديث التقدم
                    progress.advance(task)
                    
                    logger.debug(f"✅ اكتملت الصفحة {page_num + 1}")
            
            # إغلاق المستخرج
            self.extractor.close()
            
            # تجميع البيانات
            logger.info("🔗 تجميع البيانات النهائية...")
            final_data = self._compile_data(all_pages_data, total_pages)
            
            # التصدير
            logger.info(f"💾 تصدير البيانات بصيغة {self.output_format.upper()}...")
            exporter = self.exporters.get(self.output_format)
            
            if not exporter:
                logger.error(f"❌ صيغة الإخراج غير مدعومة: {self.output_format}")
                return False
            
            output_filename = f"{self.pdf_path.stem}.{self.output_format}"
            output_path = self.output_dir / output_filename
            
            exporter.export(final_data, output_path)
            
            logger.success(f"✅ تم الحفظ في: {output_path}")
            
            return True
            
        except Exception as e:
            logger.error(f"❌ فشل في المعالجة: {e}", exc_info=True)
            self.extractor.close()
            return False
    
    def _process_single_page(self, page_num: int) -> Dict[str, Any]:
        """
        معالجة صفحة واحدة
        
        Args:
            page_num: رقم الصفحة (0-indexed)
            
        Returns:
            قاموس يحتوي على بيانات الصفحة
        """
        # استخراج النص الخام
        raw_text = self.extractor.extract_page(page_num)
        
        # تنظيف النص
        cleaned_text = self.text_cleaner.clean(raw_text)
        
        # معالجة العربية إذا كانت مفعلة
        if self.arabic_mode and self.arabic_handler:
            cleaned_text = self.arabic_handler.process(cleaned_text)
            logger.debug(f"🇸🇦 تمت معالجة الصفحة {page_num + 1} بالعربية")
        
        return {
            'page_number': page_num + 1,
            'text': cleaned_text,
            'metadata': {
                'arabic_processed': self.arabic_mode
            }
        }
    
    def _compile_data(
        self,
        pages_data: list,
        total_pages: int
    ) -> Dict[str, Any]:
        """
        تجميع بيانات الصفحات في هيكل موحد
        
        Args:
            pages_data: قائمة ببيانات الصفحات
            total_pages: العدد الكلي للصفحات
            
        Returns:
            هيكل بيانات موحد
        """
        return {
            'source_file': self.pdf_path.name,
            'total_pages': total_pages,
            'arabic_mode': self.arabic_mode,
            'output_format': self.output_format,
            'pages': pages_data,
            'full_text': '\n\n'.join([p['text'] for p in pages_data])
        }
