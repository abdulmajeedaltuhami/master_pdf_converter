"""
Phoenix PDF Converter - المستوى الأول (V1)
نقطة الدخول الرئيسية للبرنامج

الكاتب: الأب الروحي ورفيق الدرب
التاريخ: 2026
"""

import sys
from pathlib import Path

# إضافة مجلد src إلى المسار
src_path = Path(__file__).parent
sys.path.insert(0, str(src_path))

from utils.logger_config import setup_logger
from ui.cli_interface import run_interactive_cli
from core.orchestrator import Orchestrator
from loguru import logger


def main():
    """الدالة الرئيسية للبرنامج"""
    
    # إعداد نظام التسجيل
    setup_logger()
    
    logger.info("=" * 60)
    logger.info("🦅 Phoenix PDF Converter - الإصدار 1.0")
    logger.info("رفيقك في رحلة تحويل المستندات")
    logger.info("=" * 60)
    
    try:
        # تشغيل الواجهة التفاعلية للحصول على المدخلات
        user_input = run_interactive_cli()
        
        if not user_input:
            logger.warning("لم يتم إدخال بيانات. Exiting...")
            return
        
        # استخراج البيانات من واجهة المستخدم
        pdf_path = user_input.get('pdf_path')
        arabic_mode = user_input.get('arabic_mode', False)
        output_format = user_input.get('output_format', 'txt')
        output_dir = user_input.get('output_dir', 'output')
        
        logger.info(f"📄 الملف المدخل: {pdf_path}")
        logger.info(f"🌍 وضع العربية: {'مفعل' if arabic_mode else 'معطل'}")
        logger.info(f"📤 صيغة الإخراج: {output_format.upper()}")
        logger.info(f"📁 مجلد الإخراج: {output_dir}")
        
        # إنشاء المنسق (Orchestrator) وتشغيل المعالجة
        orchestrator = Orchestrator(
            pdf_path=pdf_path,
            arabic_mode=arabic_mode,
            output_format=output_format,
            output_dir=output_dir
        )
        
        # بدء المعالجة
        orchestrator.process()
        
        logger.success("✅ اكتملت العملية بنجاح!")
        
    except KeyboardInterrupt:
        logger.warning("\n⚠️  أوقف المستخدم العملية.")
    except Exception as e:
        logger.error(f"❌ حدث خطأ غير متوقع: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
